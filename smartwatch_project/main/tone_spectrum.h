#ifndef TONE_SPECTRUM_H
#define TONE_SPECTRUM_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// Busca un tono claro (un pitido) en un tramo corto de audio a 16 kHz: logica pura, con enteros
// (el ESP32-C6 no tiene unidad de coma flotante).

#define TONE_FRAME_SAMPLES   512    // 32 ms
#define TONE_BINS            161    // bandas de 31.25 Hz, de 0 a 5000 Hz
#define TONE_BIN_HZ(bin)     ((bin) * 125 / 4)
#define TONE_NONE            (-1)

// Los niveles van en 1/256 de octava de energia (log2): 850 son unos 10 dB.
#define TONE_DB(db)          ((db) * 850 / 10)

typedef struct {
    int tone;                       // banda del tono, o TONE_NONE si nada destaca
    int16_t level[TONE_BINS];       // nivel de cada banda
} tone_frame_t;

// Prepara las tablas. Llamar una vez antes de tone_spectrum_analyze.
void tone_spectrum_init(void);

// Analiza TONE_FRAME_SAMPLES muestras. Usa memoria estatica: solo desde una tarea.
void tone_spectrum_analyze(const int16_t *samples, tone_frame_t *out);

#ifdef __cplusplus
}
#endif

#endif // TONE_SPECTRUM_H
