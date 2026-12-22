#ifndef ALERT_MODULE_H
#define ALERT_MODULE_H

#ifdef __cplusplus
extern "C" {
#endif

typedef enum {
    ALERT_NONE,
    ALERT_LOW,
    ALERT_MEDIUM,
    ALERT_HIGH,
} alert_level_t;

#include <stdint.h>

// Una muestra mas vieja que esto no cuenta para el promedio. Las muestras solo llegan cuando
// hay sonido, asi que sin esto, despues de un rato en silencio un sonido debil se promediaria
// con lecturas altas de hace minutos y daria una alerta falsa. Con una clasificacion cada ~2 s,
// 10 s cubren las 3 muestras de la ventana con margen.
#define ALERT_SAMPLE_MAX_AGE_MS 10000u

// Umbral para vibrar (en %) de una clase que no define el suyo.
#define ALERT_DEFAULT_VIBRATE_PCT 60

void alert_module_init(void);

// Agrega una lectura de confianza (0.0-1.0) para una clase, y devuelve el nivel
// post-procesado (promedio de las ultimas muestras recientes) para esa clase.
// now_ms es el momento de la lectura en milisegundos; solo importan las diferencias.
// vibrate_pct es el promedio (en %) desde el que esa clase vibra (MEDIUM); LOW empieza 10 puntos
// antes y HIGH 10 puntos despues. Cada clase tiene el suyo porque el modelo no puntua todas igual.
alert_level_t alert_module_add_sample(const char *label, float confidence, uint32_t now_ms, int vibrate_pct);

#ifdef __cplusplus
}
#endif

#endif // ALERT_MODULE_H