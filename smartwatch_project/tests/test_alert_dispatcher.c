#include "unity.h"
#include "alert_dispatcher.h"
#include "alert_module.h"
#include "alert_catalog.h"
#include <string.h>

// --- Salidas falsas: guardan lo que el dispatcher les pide -----------------

#define MAX_CALLS 16

static int   audio_levels[MAX_CALLS];
static int   audio_level_count;

static char  notifications[MAX_CALLS][64];
static int   notification_count;

static char  vibrations[MAX_CALLS][64];
static int   vibration_count;

static struct { char label[32]; float confidence; } inferences[MAX_CALLS];
static int   inference_count;

static struct { char label[32]; int level; } icons[MAX_CALLS];
static int   icon_count;

static void fake_audio_level(int level_pct)
{
    audio_levels[audio_level_count++] = level_pct;
}

static void fake_notification(const char *text)
{
    strcpy(notifications[notification_count++], text);
}

static bool motor_busy;

static bool fake_vibrate(const char *text)
{
    if (motor_busy) return false;
    strcpy(vibrations[vibration_count++], text);
    return true;
}

static void fake_inference(const char *label, float confidence)
{
    strcpy(inferences[inference_count].label, label);
    inferences[inference_count].confidence = confidence;
    inference_count++;
}

static void fake_alert_icon(const char *label, int level)
{
    strcpy(icons[icon_count].label, label);
    icons[icon_count].level = level;
    icon_count++;
}

static int   wake_count;

static int   alarm_count;
static const char *alarm_text;

static void fake_alarm(const char *text)
{
    alarm_text = text;
    alarm_count++;
}

static void fake_wake_screen(void)
{
    wake_count++;
}

static const alert_outputs_t OUTPUTS = {
    .audio_level   = fake_audio_level,
    .inference     = fake_inference,
    .alert_icon    = fake_alert_icon,
    .notification  = fake_notification,
    .vibrate_morse = fake_vibrate,
    .alarm         = fake_alarm,
    .wake_screen   = fake_wake_screen,
};

void setUp(void)
{
    audio_level_count = notification_count = vibration_count = inference_count = icon_count = 0;
    wake_count = alarm_count = 0;
    motor_busy = false;
    alert_dispatcher_init(&OUTPUTS);
}

void tearDown(void) {}

// --- Ayudas ----------------------------------------------------------------

static const char *catalog_label(size_t index) { return alert_catalog_get(index)->label; }
static const char *catalog_morse(size_t index) { return alert_catalog_get(index)->morse; }

// Confianza a tantos puntos (%) del umbral de vibrar de esa clase. Cada clase tiene el suyo en el
// catalogo: -5 cae en LOW y +5 en MEDIUM, valga lo que valga.
static float near_threshold(size_t index, int points)
{
    return (alert_catalog_get(index)->vibrate_pct + points) / 100.0f;
}

// Resultado de una clasificacion con una sola clase.
static ei_wrapper_result_t single(const char *label, float confidence)
{
    ei_wrapper_result_t r;
    memset(&r, 0, sizeof(r));
    strcpy(r.classifications[0].label, label);
    r.classifications[0].confidence = confidence;
    r.count = 1;
    r.best_index = 0;
    return r;
}

// --- Nivel de audio y ruido fuerte -----------------------------------------

static void test_audio_level_is_forwarded_unchanged(void)
{
    alert_dispatcher_on_audio_level(0);
    alert_dispatcher_on_audio_level(55);
    alert_dispatcher_on_audio_level(100);
    TEST_ASSERT_EQUAL(3, audio_level_count);
    TEST_ASSERT_EQUAL(0,   audio_levels[0]);
    TEST_ASSERT_EQUAL(55,  audio_levels[1]);
    TEST_ASSERT_EQUAL(100, audio_levels[2]);
}

// El umbral de ruido fuerte es 90: a 89 no pasa nada, a 90 se avisa y se vibra la "I".
static void test_loud_sound_threshold(void)
{
    alert_dispatcher_on_audio_level(89);
    TEST_ASSERT_EQUAL(0, notification_count);
    TEST_ASSERT_EQUAL(0, vibration_count);

    alert_dispatcher_on_audio_level(90);
    TEST_ASSERT_EQUAL(1, notification_count);
    TEST_ASSERT_EQUAL_STRING("Ruido fuerte cerca!", notifications[0]);
    TEST_ASSERT_EQUAL(1, vibration_count);
    TEST_ASSERT_EQUAL_STRING("I", vibrations[0]);
}

// Solo avisa al subir: mientras siga fuerte no repite, y vuelve a avisar tras bajar.
static void test_loud_sound_warns_only_on_the_rising_edge(void)
{
    alert_dispatcher_on_audio_level(95);
    alert_dispatcher_on_audio_level(100);
    alert_dispatcher_on_audio_level(90);
    TEST_ASSERT_EQUAL(1, notification_count);
    TEST_ASSERT_EQUAL(1, vibration_count);

    alert_dispatcher_on_audio_level(10);
    alert_dispatcher_on_audio_level(95);
    TEST_ASSERT_EQUAL(2, notification_count);
    TEST_ASSERT_EQUAL(2, vibration_count);
}

// Tras init el estado de "ruido fuerte" vuelve a cero: sin eso, un ruido fuerte que ya
// estaba sonando antes del reinicio no avisaria.
static void test_init_resets_the_loud_sound_state(void)
{
    alert_dispatcher_on_audio_level(95);
    alert_dispatcher_init(&OUTPUTS);
    alert_dispatcher_on_audio_level(95);
    TEST_ASSERT_EQUAL(2, notification_count);
}

// --- Clasificaciones -------------------------------------------------------

// Una alerta necesita que el sonido se repita en dos clasificaciones (ver alert_module): la
// primera no vibra, la segunda si.
static void test_high_level_vibrates_the_morse_of_its_class(void)
{
    ei_wrapper_result_t r = single(catalog_label(0), 0.9f);
    alert_dispatcher_on_classification(&r);
    TEST_ASSERT_EQUAL(0, vibration_count);
    alert_dispatcher_on_classification(&r);
    TEST_ASSERT_EQUAL(1, vibration_count);
    TEST_ASSERT_EQUAL_STRING(catalog_morse(0), vibrations[0]);
}

static void test_medium_level_vibrates_too(void)
{
    ei_wrapper_result_t r = single(catalog_label(1), near_threshold(1, 5));
    alert_dispatcher_on_classification(&r);
    alert_dispatcher_on_classification(&r);
    TEST_ASSERT_EQUAL(1, vibration_count);
    TEST_ASSERT_EQUAL_STRING(catalog_morse(1), vibrations[0]);
}

// LOW (justo bajo el umbral) y NONE (0.1) actualizan el icono pero no hacen vibrar.
static void test_low_and_none_levels_do_not_vibrate(void)
{
    ei_wrapper_result_t r = single(catalog_label(0), near_threshold(0, -5));
    r.classifications[1] = (ei_wrapper_classification_t){ .confidence = 0.1f };
    strcpy(r.classifications[1].label, catalog_label(1));
    r.count = 2;

    alert_dispatcher_on_classification(&r);
    alert_dispatcher_on_classification(&r);
    TEST_ASSERT_EQUAL(4, icon_count);
    TEST_ASSERT_EQUAL(ALERT_LOW, icons[2].level);    // repetido
    TEST_ASSERT_EQUAL(ALERT_NONE, icons[3].level);   // 0.1 repetido
    TEST_ASSERT_EQUAL(0, vibration_count);
}

// Una etiqueta que el catalogo no conoce no tiene morse: no vibra, pero su icono se actualiza.
static void test_unknown_class_does_not_vibrate_but_updates_its_icon(void)
{
    ei_wrapper_result_t r = single("dog-barking", 0.9f);
    alert_dispatcher_on_classification(&r);
    alert_dispatcher_on_classification(&r);
    TEST_ASSERT_EQUAL(0, vibration_count);
    TEST_ASSERT_EQUAL(2, icon_count);
    TEST_ASSERT_EQUAL_STRING("dog-barking", icons[1].label);
    TEST_ASSERT_EQUAL(ALERT_HIGH, icons[1].level);
}

// Cada clase del resultado recibe su propio nivel, en el orden en que llegan.
static void test_each_class_updates_its_icon_with_its_own_level(void)
{
    ei_wrapper_result_t r;
    memset(&r, 0, sizeof(r));
    const float confidences[3] = { 0.9f, near_threshold(1, 5), 0.1f };
    for (int i = 0; i < 3; i++) {
        strcpy(r.classifications[i].label, catalog_label((size_t)i));
        r.classifications[i].confidence = confidences[i];
    }
    r.count = 3;

    alert_dispatcher_on_classification(&r);
    alert_dispatcher_on_classification(&r);   // con la 2a muestra el nivel refleja la confianza
    TEST_ASSERT_EQUAL(6, icon_count);
    TEST_ASSERT_EQUAL_STRING(catalog_label(0), icons[3].label);
    TEST_ASSERT_EQUAL(ALERT_HIGH,   icons[3].level);
    TEST_ASSERT_EQUAL_STRING(catalog_label(1), icons[4].label);
    TEST_ASSERT_EQUAL(ALERT_MEDIUM, icons[4].level);
    TEST_ASSERT_EQUAL_STRING(catalog_label(2), icons[5].label);
    TEST_ASSERT_EQUAL(ALERT_NONE,   icons[5].level);
}

// Al mensaje de inferencia llega la mejor clase (best_index), no la primera.
static void test_inference_message_carries_the_best_class(void)
{
    ei_wrapper_result_t r = single("noise", 0.2f);
    strcpy(r.classifications[1].label, "fire");
    r.classifications[1].confidence = 0.8f;
    r.count = 2;
    r.best_index = 1;

    alert_dispatcher_on_classification(&r);
    TEST_ASSERT_EQUAL(1, inference_count);
    TEST_ASSERT_EQUAL_STRING("fire", inferences[0].label);
    TEST_ASSERT_EQUAL_FLOAT(0.8f, inferences[0].confidence);
}

// Una alerta de clase (nivel medio o alto) enciende la pantalla.
static void test_class_alert_wakes_the_screen(void)
{
    ei_wrapper_result_t high = single(catalog_label(0), 0.9f);
    alert_dispatcher_on_classification(&high);
    TEST_ASSERT_EQUAL(0, wake_count);   // una sola deteccion aun no es alerta
    alert_dispatcher_on_classification(&high);
    TEST_ASSERT_EQUAL(1, wake_count);

    ei_wrapper_result_t medium = single(catalog_label(1), near_threshold(1, 5));
    alert_dispatcher_on_classification(&medium);
    alert_dispatcher_on_classification(&medium);
    TEST_ASSERT_EQUAL(2, wake_count);
}

// Una clase con nivel bajo o nulo, o una etiqueta que no es alerta, no enciende la pantalla.
static void test_weak_or_unknown_detections_do_not_wake_the_screen(void)
{
    ei_wrapper_result_t low = single(catalog_label(0), near_threshold(0, -5));
    alert_dispatcher_on_classification(&low);
    ei_wrapper_result_t unknown = single("dog-barking", 0.9f);
    alert_dispatcher_on_classification(&unknown);
    TEST_ASSERT_EQUAL(0, wake_count);
}

// El ruido fuerte enciende la pantalla solo al empezar: mientras siga fuerte no la vuelve a
// encender, y tras bajar y subir otra vez si.
static void test_loud_sound_wakes_the_screen_only_when_it_starts(void)
{
    alert_dispatcher_on_audio_level(89);
    TEST_ASSERT_EQUAL(0, wake_count);

    alert_dispatcher_on_audio_level(95);
    alert_dispatcher_on_audio_level(100);
    TEST_ASSERT_EQUAL(1, wake_count);

    alert_dispatcher_on_audio_level(10);
    alert_dispatcher_on_audio_level(95);
    TEST_ASSERT_EQUAL(2, wake_count);
}

// --- Pausa entre vibraciones -------------------------------------------------

// Una deteccion muy segura en now_ms. Hacen falta dos seguidas para que sea alerta.
static void hear(const char *label, uint32_t now_ms)
{
    ei_wrapper_result_t r = single(label, 0.95f);
    r.timestamp_ms = now_ms;
    alert_dispatcher_on_classification(&r);
}

static void test_ambulance_and_baby_repeat_every_10_seconds(void)
{
    const char *const labels[] = { "ambulance", "baby-crying" };
    for (int i = 0; i < 2; i++) {
        setUp();
        hear(labels[i], 1000);
        hear(labels[i], 3000);               // primera vibracion
        hear(labels[i], 8000);
        hear(labels[i], 12999);
        TEST_ASSERT_EQUAL(1, vibration_count);
        hear(labels[i], 13000);
        TEST_ASSERT_EQUAL(2, vibration_count);
    }
}

static void test_fire_repeats_every_5_seconds(void)
{
    hear("fire", 1000);
    hear("fire", 3000);
    hear("fire", 7999);
    TEST_ASSERT_EQUAL(1, vibration_count);
    hear("fire", 8000);
    TEST_ASSERT_EQUAL(2, vibration_count);
}

// La pausa es de cada clase: una sirena no retrasa el aviso de fuego.
static void test_each_class_has_its_own_pause(void)
{
    hear("ambulance", 1000);
    hear("ambulance", 2000);
    hear("fire", 3000);
    hear("fire", 4000);
    TEST_ASSERT_EQUAL(2, vibration_count);
    TEST_ASSERT_EQUAL_STRING("A", vibrations[0]);
    TEST_ASSERT_EQUAL_STRING("F", vibrations[1]);
}

// Durante la pausa la pantalla sigue encendida y el icono al dia.
static void test_the_pause_does_not_affect_the_screen(void)
{
    hear("ambulance", 1000);
    hear("ambulance", 2000);
    hear("ambulance", 4000);
    TEST_ASSERT_EQUAL(1, vibration_count);
    TEST_ASSERT_EQUAL(2, wake_count);
    TEST_ASSERT_EQUAL(3, icon_count);
}

// Si el motor estaba ocupado, se reintenta en la siguiente deteccion sin esperar la pausa.
static void test_a_rejected_vibration_is_retried(void)
{
    motor_busy = true;
    hear("ambulance", 1000);
    hear("ambulance", 2000);
    alert_dispatcher_on_alarm(2500);
    TEST_ASSERT_EQUAL(0, vibration_count);
    motor_busy = false;
    hear("ambulance", 4000);
    alert_dispatcher_on_alarm(4500);
    TEST_ASSERT_EQUAL(2, vibration_count);
}

// --- Alarmas por su patron ---------------------------------------------------

static void test_alarm_shows_its_text_vibrates_and_wakes_the_screen(void)
{
    alert_dispatcher_on_alarm(1000);
    TEST_ASSERT_EQUAL(1, alarm_count);
    TEST_ASSERT_EQUAL_STRING("Alarma sonando cerca", alarm_text);
    TEST_ASSERT_EQUAL(1, vibration_count);
    TEST_ASSERT_EQUAL_STRING("O", vibrations[0]);
    TEST_ASSERT_EQUAL(1, wake_count);
}

// Mientras siga, el texto se renueva siempre pero la vibracion solo cada 6 s.
static void test_alarm_vibrates_again_only_after_a_pause(void)
{
    alert_dispatcher_on_alarm(1000);
    alert_dispatcher_on_alarm(6999);
    TEST_ASSERT_EQUAL(2, alarm_count);
    TEST_ASSERT_EQUAL(1, vibration_count);
    alert_dispatcher_on_alarm(7000);
    TEST_ASSERT_EQUAL(2, vibration_count);
    TEST_ASSERT_EQUAL(3, wake_count);   // la pantalla se renueva siempre
}

// Si el modelo acaba de decir fuego, su vibracion (F) manda; pasado un rato la alarma vibra.
static void test_alarm_does_not_vibrate_right_after_a_fire_alert(void)
{
    ei_wrapper_result_t fire = single("fire", 0.9f);
    fire.timestamp_ms = 5000;
    alert_dispatcher_on_classification(&fire);
    alert_dispatcher_on_classification(&fire);
    TEST_ASSERT_EQUAL(1, vibration_count);

    alert_dispatcher_on_alarm(8000);
    TEST_ASSERT_EQUAL(1, alarm_count);
    TEST_ASSERT_EQUAL(1, vibration_count);
    alert_dispatcher_on_alarm(15000);
    TEST_ASSERT_EQUAL(2, vibration_count);
    TEST_ASSERT_EQUAL_STRING("O", vibrations[1]);
}

// Solo el fuego la calla: un llanto o una sirena no ocultan otra alarma.
static void test_other_classes_do_not_silence_the_alarm(void)
{
    ei_wrapper_result_t baby = single("baby-crying", 0.95f);
    baby.timestamp_ms = 5000;
    alert_dispatcher_on_classification(&baby);
    alert_dispatcher_on_classification(&baby);
    alert_dispatcher_on_alarm(6000);
    TEST_ASSERT_EQUAL(2, vibration_count);
}

// Una salida sin conectar se ignora en vez de romper.
static void test_missing_outputs_are_ignored(void)
{
    alert_dispatcher_init(NULL);
    ei_wrapper_result_t r = single(catalog_label(0), 0.9f);
    alert_dispatcher_on_audio_level(95);
    alert_dispatcher_on_alarm(0);
    alert_dispatcher_on_classification(&r);
    TEST_ASSERT_EQUAL(0, audio_level_count + notification_count + vibration_count + inference_count + icon_count);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_audio_level_is_forwarded_unchanged);
    RUN_TEST(test_loud_sound_threshold);
    RUN_TEST(test_loud_sound_warns_only_on_the_rising_edge);
    RUN_TEST(test_init_resets_the_loud_sound_state);
    RUN_TEST(test_high_level_vibrates_the_morse_of_its_class);
    RUN_TEST(test_medium_level_vibrates_too);
    RUN_TEST(test_low_and_none_levels_do_not_vibrate);
    RUN_TEST(test_unknown_class_does_not_vibrate_but_updates_its_icon);
    RUN_TEST(test_each_class_updates_its_icon_with_its_own_level);
    RUN_TEST(test_inference_message_carries_the_best_class);
    RUN_TEST(test_class_alert_wakes_the_screen);
    RUN_TEST(test_weak_or_unknown_detections_do_not_wake_the_screen);
    RUN_TEST(test_loud_sound_wakes_the_screen_only_when_it_starts);
    RUN_TEST(test_ambulance_and_baby_repeat_every_10_seconds);
    RUN_TEST(test_fire_repeats_every_5_seconds);
    RUN_TEST(test_each_class_has_its_own_pause);
    RUN_TEST(test_the_pause_does_not_affect_the_screen);
    RUN_TEST(test_a_rejected_vibration_is_retried);
    RUN_TEST(test_alarm_shows_its_text_vibrates_and_wakes_the_screen);
    RUN_TEST(test_alarm_vibrates_again_only_after_a_pause);
    RUN_TEST(test_alarm_does_not_vibrate_right_after_a_fire_alert);
    RUN_TEST(test_other_classes_do_not_silence_the_alarm);
    RUN_TEST(test_missing_outputs_are_ignored);
    return UNITY_END();
}
