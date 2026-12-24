#ifndef ALARM_PATTERN_H
#define ALARM_PATTERN_H

#include <stdbool.h>
#include <stdint.h>
#include "tone_spectrum.h"

#ifdef __cplusplus
extern "C" {
#endif

// Reconoce una alarma cualquiera (de incendio, microondas, temporizador...) por su patron, no por
// el aparato que suena. Logica pura: recibe el tono de cada tramo de 32 ms y aplica dos reglas:
//   1. Pitidos: ALARM_BEEPS_NEEDED del mismo tono y duracion parecida, con ritmo parejo (se admite
//      una pausa entre grupos, como en "pi pi pi ... pi pi pi") y apagados entre uno y otro.
//   2. Tono fijo: el mismo tono casi sin interrupcion durante ALARM_STEADY_FRAMES.
// Los valores salen de grabaciones hechas con el reloj (2026-12-24).

#define ALARM_BEEPS_NEEDED     4
#define ALARM_STEADY_FRAMES    156     // 5 s
#define ALARM_PATTERN_HISTORY  48      // pitidos que se recuerdan

typedef struct {
    int32_t start;                     // tramo en que empezo
    int32_t level_sum;                 // nivel de la banda mientras sonaba
    int32_t off_sum;                   // y justo despues, para ver si se apago
    int16_t frames;                    // duracion, con los tramos perdidos incluidos
    int16_t on_frames;                 // tramos en que se oyo (los de level_sum)
    int8_t off_frames;
    bool off_done;
    uint8_t tone;
} alarm_beep_t;

typedef struct {
    int32_t frame;
    alarm_beep_t beeps[ALARM_PATTERN_HISTORY];
    int beep_count;                    // total; se guardan los ultimos
    bool in_beep;                      // hay un pitido en curso
    alarm_beep_t current;
    int32_t last_tone_frame;
    uint8_t steady_ring[ALARM_STEADY_FRAMES];
    uint8_t steady_hist[TONE_BINS + 1];
} alarm_pattern_t;

void alarm_pattern_init(alarm_pattern_t *p);

// Agrega el siguiente tramo. Devuelve true cada vez que el patron se cumple: con cada pitido
// mientras la alarma siga, o en cada tramo si es un tono fijo.
bool alarm_pattern_add(alarm_pattern_t *p, const tone_frame_t *f);

#ifdef __cplusplus
}
#endif

#endif // ALARM_PATTERN_H
