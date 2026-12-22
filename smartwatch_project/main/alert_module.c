#include "alert_module.h"
#include <string.h>
#include <stdbool.h>

#define ALERT_MAX_LABELS     8
// Ultimas muestras que se recuerdan por clase, y cuantas de ellas (las mejores) se promedian.
// Un sonido intermitente (una alarma de pitidos, por ejemplo) solo se reconoce en parte de las
// ventanas: el resto cae en las pausas. Promediar todas diluia las detecciones buenas con las
// pausas y nunca llegaba a alertar; promediar solo las mejores exige repeticion (una sola
// deteccion aislada da la mitad de su valor) sin castigar las pausas.
#define ALERT_WINDOW_SIZE    4
#define ALERT_TOP_SAMPLES    2

// LOW empieza estos puntos (%) antes del umbral de vibrar de la clase, y HIGH los mismos despues.
#define ALERT_LEVEL_STEP_PCT  10

// Para vibrar, la segunda mejor muestra tiene que llegar al menos a esto. Con un umbral de 60 % o
// mas ya se cumple siempre; con uno mas bajo evita que un solo pico aislado (0.98 y 0 -> 0.49)
// haga vibrar el reloj.
#define ALERT_MIN_SECOND_SAMPLE  0.2f

typedef struct {
    char label[32];
    bool in_use;
    float buffer[ALERT_WINDOW_SIZE];
    uint32_t time_ms[ALERT_WINDOW_SIZE];   // cuando llego cada muestra
    int head;
    int count;
} alert_window_t;

static alert_window_t windows[ALERT_MAX_LABELS];

void alert_module_init(void)
{
    memset(windows, 0, sizeof(windows));
}

static alert_window_t *find_or_register(const char *label)
{
    for (int i = 0; i < ALERT_MAX_LABELS; i++) {
        if (windows[i].in_use && strncmp(windows[i].label, label, sizeof(windows[i].label) - 1) == 0) {
            return &windows[i];
        }
    }
    for (int i = 0; i < ALERT_MAX_LABELS; i++) {
        if (!windows[i].in_use) {
            windows[i].in_use = true;
            strncpy(windows[i].label, label, sizeof(windows[i].label) - 1);
            return &windows[i];
        }
    }
    return NULL; // se llego al maximo de clases registradas
}

static alert_level_t level_from_average(float avg, float second_best, int vibrate_pct)
{
    if (avg < (vibrate_pct - ALERT_LEVEL_STEP_PCT) / 100.0f)  return ALERT_NONE;
    if (avg < vibrate_pct / 100.0f)                           return ALERT_LOW;
    if (second_best < ALERT_MIN_SECOND_SAMPLE)                return ALERT_LOW;   // pico aislado
    if (avg < (vibrate_pct + ALERT_LEVEL_STEP_PCT) / 100.0f)  return ALERT_MEDIUM;
    return ALERT_HIGH;
}

alert_level_t alert_module_add_sample(const char *label, float confidence, uint32_t now_ms, int vibrate_pct)
{
    alert_window_t *w = find_or_register(label);
    if (w == NULL) return ALERT_NONE;

    w->buffer[w->head] = confidence;
    w->time_ms[w->head] = now_ms;
    w->head = (w->head + 1) % ALERT_WINDOW_SIZE;
    if (w->count < ALERT_WINDOW_SIZE) w->count++;

    // Solo cuentan las muestras recientes: tras un rato sin sonido, lo que se oyo antes ya no
    // describe lo que pasa ahora. La resta sin signo es correcta aunque now_ms haya dado la
    // vuelta.
    float recent[ALERT_WINDOW_SIZE];
    int n = 0;
    for (int i = 0; i < w->count; i++) {
        if ((uint32_t)(now_ms - w->time_ms[i]) <= ALERT_SAMPLE_MAX_AGE_MS) {
            recent[n++] = w->buffer[i];
        }
    }

    // Promedio de las ALERT_TOP_SAMPLES mejores; si hay menos muestras, las que faltan valen 0.
    float sum = 0.0f;
    float worst_top = 0.0f;   // la peor de las mejores (la segunda); 0 si falta
    for (int k = 0; k < ALERT_TOP_SAMPLES; k++) {
        int best = -1;
        for (int i = 0; i < n; i++) {
            if (best < 0 || recent[i] > recent[best]) best = i;
        }
        worst_top = 0.0f;
        if (best >= 0) {
            worst_top = recent[best];
            sum += recent[best];
            recent[best] = recent[--n];   // la saca de la lista
        }
    }

    return level_from_average(sum / ALERT_TOP_SAMPLES, worst_top, vibrate_pct);
}