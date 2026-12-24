#ifndef ALARM_DETECTOR_H
#define ALARM_DETECTOR_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// Detector de alarmas por su patron, aparte del modelo. Corta el audio seguido del microfono en
// tramos, busca el tono de cada uno (tone_spectrum) y el patron (alarm_pattern).

// Se oye una alarma. Se repite mientras siga, como mucho una vez por segundo.
typedef void (*alarm_detector_cb_t)(void);

void alarm_detector_init(alarm_detector_cb_t on_alarm);

// Siguiente trozo de audio (16 kHz), de cualquier tamano y sin huecos. Siempre desde la misma
// tarea; el aviso se da dentro de esta llamada.
void alarm_detector_on_chunk(const int16_t *samples, int n);

#ifdef __cplusplus
}
#endif

#endif // ALARM_DETECTOR_H
