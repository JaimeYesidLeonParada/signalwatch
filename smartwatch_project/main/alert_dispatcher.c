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

static alert_outputs_t outputs;
static bool was_loud = false;
// Las escriben tareas distintas (captura y clasificacion), pero cada una tiene un solo dueno.
static uint32_t last_alarm_ms;
static bool alarm_notified;
static volatile uint32_t last_fire_ms;
static volatile bool fire_notified;

static const char *morse_for_alert_label(const char *label)
{
    int idx = alert_catalog_index_of(label);
    return (idx >= 0) ? alert_catalog_get((size_t)idx)->morse : NULL;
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
    alarm_notified = false;
    fire_notified = false;
}

void alert_dispatcher_on_alarm(uint32_t now_ms)
{
    if (outputs.alarm) outputs.alarm(ALARM_TEXT);

    // Las restas sin signo son correctas aunque now_ms haya dado la vuelta.
    if (fire_notified && (uint32_t)(now_ms - last_fire_ms) < FIRE_PRIORITY_MS) return;
    if (alarm_notified && (uint32_t)(now_ms - last_alarm_ms) < ALARM_REPEAT_MS) return;
    alarm_notified = true;
    last_alarm_ms = now_ms;
    ESP_LOGI(TAG, "alarma reconocida por su patron");
    if (outputs.vibrate_morse) outputs.vibrate_morse(ALARM_MORSE);
    if (outputs.wake_screen)   outputs.wake_screen();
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
            const char *morse = morse_for_alert_label(label);
            if (strcmp(label, FIRE_LABEL) == 0) {
                last_fire_ms = result->timestamp_ms;
                fire_notified = true;
            }
            if (morse != NULL && outputs.vibrate_morse) {
                outputs.vibrate_morse(morse);
            }
            // De las clases del modelo, solo las del catalogo encienden la pantalla.
            if (morse != NULL && outputs.wake_screen) {
                outputs.wake_screen();
            }
        }
    }
}
