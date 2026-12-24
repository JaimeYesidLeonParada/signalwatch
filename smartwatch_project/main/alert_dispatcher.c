#include "alert_dispatcher.h"
#include <stdbool.h>
#include <string.h>
#include "esp_log.h"
#include "alert_module.h"
#include "alert_catalog.h"

#define LOUD_SOUND_THRESHOLD   90

// Alarma reconocida por su patron. La "O" son tres vibraciones largas.
#define ALARM_TEXT             "Alarma sonando cerca"
#define ALARM_MORSE            "O"
#define ALARM_REPEAT_MS        6000u    // cada cuanto se repite la vibracion mientras siga
#define FIRE_LABEL             "fire"
#define FIRE_PRIORITY_MS       10000u   // tras un aviso de fuego del modelo, la alarma no vibra

static const char *TAG = "alert_dispatcher";

static const char *const ALERT_LEVEL_NAMES[] = { "NONE", "LOW", "MEDIUM", "HIGH" };

// Ultima vibracion de una alerta, para no repetirla mientras el sonido siga.
typedef struct {
    bool vibrated;
    uint32_t last_ms;
} vibration_pause_t;

static alert_outputs_t outputs;
static bool was_loud = false;
// Las escriben tareas distintas (captura y clasificacion), pero cada una tiene un solo dueno.
static vibration_pause_t alarm_pause;
static vibration_pause_t class_pause[ALERT_CATALOG_MAX];   // mismo indice que el catalogo
static volatile uint32_t last_fire_ms;
static volatile bool fire_notified;

// Vibra si ya paso repeat_ms desde la ultima vez. Si el motor esta ocupado no cuenta como vibrada:
// se reintenta en la siguiente deteccion, sin esperar la pausa. Devuelve si vibro.
static bool vibrate_with_pause(vibration_pause_t *pause, const char *morse, uint32_t repeat_ms, uint32_t now_ms)
{
    // La resta sin signo es correcta aunque now_ms haya dado la vuelta.
    if (pause->vibrated && (uint32_t)(now_ms - pause->last_ms) < repeat_ms) return false;
    if (outputs.vibrate_morse == NULL || !outputs.vibrate_morse(morse)) return false;
    pause->vibrated = true;
    pause->last_ms = now_ms;
    return true;
}

static int vibrate_pct_for_label(const char *label)
{
    int idx = alert_catalog_index_of(label);
    return (idx >= 0) ? alert_catalog_get((size_t)idx)->vibrate_pct : ALERT_DEFAULT_VIBRATE_PCT;
}

void alert_dispatcher_init(const alert_outputs_t *out)
{
    if (out != NULL) outputs = *out;
    else             memset(&outputs, 0, sizeof(outputs));

    alert_module_init();
    was_loud = false;
    memset(&alarm_pause, 0, sizeof(alarm_pause));
    memset(class_pause, 0, sizeof(class_pause));
    fire_notified = false;
}

void alert_dispatcher_on_alarm(uint32_t now_ms)
{
    if (outputs.alarm) outputs.alarm(ALARM_TEXT);

    if (outputs.wake_screen) outputs.wake_screen();

    if (fire_notified && (uint32_t)(now_ms - last_fire_ms) < FIRE_PRIORITY_MS) return;
    if (vibrate_with_pause(&alarm_pause, ALARM_MORSE, ALARM_REPEAT_MS, now_ms)) {
        ESP_LOGI(TAG, "alarma reconocida por su patron");
    }
}

void alert_dispatcher_on_audio_level(int level_pct)
{
    if (outputs.audio_level) outputs.audio_level(level_pct);

    bool is_loud = (level_pct >= LOUD_SOUND_THRESHOLD);
    if (is_loud && !was_loud) {
        if (outputs.vibrate_morse) outputs.vibrate_morse("I");
        if (outputs.notification)  outputs.notification("Ruido fuerte cerca!");
        // Solo al empezar el ruido: si dura, la pantalla se apaga con su tiempo normal.
        if (outputs.wake_screen)   outputs.wake_screen();
    }
    was_loud = is_loud;
}

void alert_dispatcher_on_classification(const ei_wrapper_result_t *result)
{
    if (outputs.inference) {
        outputs.inference(result->classifications[result->best_index].label,
                          result->classifications[result->best_index].confidence);
    }

    for (int i = 0; i < result->count; i++) {
        const char *label = result->classifications[i].label;
        alert_level_t lvl = alert_module_add_sample(label, result->classifications[i].confidence,
                                                  result->timestamp_ms, vibrate_pct_for_label(label));
        ESP_LOGI(TAG, "    %s -> nivel post-procesado: %s", label, ALERT_LEVEL_NAMES[lvl]);
        if (outputs.alert_icon) outputs.alert_icon(label, (int)lvl);

        if (lvl == ALERT_HIGH || lvl == ALERT_MEDIUM) {
            // Solo las clases del catalogo avisan (noise y speech no).
            int idx = alert_catalog_index_of(label);
            if (idx < 0) continue;
            if (strcmp(label, FIRE_LABEL) == 0) {
                last_fire_ms = result->timestamp_ms;
                fire_notified = true;
            }
            const alert_class_t *c = alert_catalog_get((size_t)idx);
            vibrate_with_pause(&class_pause[idx], c->morse, c->repeat_ms, result->timestamp_ms);
            if (outputs.wake_screen) outputs.wake_screen();   // en cada deteccion: sigue encendida
        }
    }
}
