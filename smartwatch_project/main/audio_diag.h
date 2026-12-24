#ifndef AUDIO_DIAG_H
#define AUDIO_DIAG_H

#include <stdint.h>
#include "ei_wrapper.h"

// Diagnostico del audio que oye el reloj, para entender por que una clase falla:
//   1. En cada ventana clasificada escribe al log su pico, su nivel medio y cuantas muestras
//      estan saturadas (el microfono llego al tope y deformo la senal).
//   2. Si AUDIO_DIAG_DUMP esta en 1, ademas vuelca por el puerto serie el audio de una ventana
//      cada AUDIO_DIAG_DUMP_INTERVAL_MS, en base64, para convertirlo en un WAV con
//      audio-lab/tools/audiodump_to_wav.py y escucharlo, analizarlo o subirlo a Edge Impulse.
//      Con AUDIO_DIAG_DUMP_ONLY_ALERTS en 1 solo se vuelcan las ventanas que el modelo
//      clasifica como una clase de alerta (ambulancia, bebe, fuego...). Asi, con musica o
//      ruido de fondo, se capturan justo las falsas alarmas (y las alarmas reales), no el
//      ruido normal.
//
// Es solo una herramienta de diagnostico: no cambia lo que hace el reloj.

// 1 = volcar el audio por serie (genera mucho texto en el monitor). 0 = solo las estadisticas.
#define AUDIO_DIAG_DUMP              0
// 1 = volcar solo ventanas clasificadas como clase de alerta. 0 = cualquiera (cada intervalo).
#define AUDIO_DIAG_DUMP_ONLY_ALERTS  1
#define AUDIO_DIAG_DUMP_INTERVAL_MS  4000

// 1 = mandar por USB todo el audio seguido, sin huecos, para grabarlo en el PC con
// audio-lab/tools/record_audio.py (sirve para ver ritmos, que en ventanas sueltas de 1 s no se
// ven). Mientras esta activo se apaga el log. No usar a la vez que AUDIO_DIAG_DUMP.
#define AUDIO_DIAG_CONTINUOUS        0

// Reserva el buffer del volcado y lanza su tarea. Llamar una vez antes de recibir ventanas.
void audio_diag_init(void);

// Una ventana de audio ya clasificada, con su resultado. Cumple on_window de ai_listener_t.
// samples solo es valido durante la llamada: el volcado hace su propia copia.
void audio_diag_on_window(const int16_t *samples, int n, const ei_wrapper_result_t *result);

// Cada chunk del microfono. Cumple on_chunk de ai_listener_t; solo hace algo con
// AUDIO_DIAG_CONTINUOUS en 1. No bloquea: si el PC no lee a tiempo, el chunk se pierde.
void audio_diag_on_chunk(const int16_t *samples, int n);

#endif // AUDIO_DIAG_H
