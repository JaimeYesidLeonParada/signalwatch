#ifndef VIBRATOR_MODULE_H
#define VIBRATOR_MODULE_H

#include <stdbool.h>
#include <stdint.h>

void vibrator_init(void);
void vibrator_task_start(void);

// Enciende el motor durante ms milisegundos. Bloquea a quien llama hasta terminar
// y no consulta si hay un mensaje morse en curso.
void vibrator_pulse(uint32_t ms);

// Convierte el texto a codigo morse y lo vibra letra por letra.
// Soporta A-Z (mayus o minuscula), 0-9, y espacio como separador de palabra.
// Si el motor esta ocupado, el mensaje se ignora y devuelve false.
bool vibration_morse_play(const char *text);

#endif // VIBRATOR_MODULE_H