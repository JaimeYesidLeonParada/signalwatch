#ifndef ALERT_EXPIRY_H
#define ALERT_EXPIRY_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// Cuando dejar de mostrar una alerta que ya no se oye: logica pura, sin LVGL.
// El modelo solo clasifica cuando hay sonido, asi que en silencio nadie avisa de que la alerta
// termino; quien no oye la veria en pantalla sin saber que el sonido ya se fue.

#define ALERT_EXPIRY_SLOTS  9

// Tiempo sin volver a oir una alerta tras el que se da por terminada.
#define ALERT_EXPIRY_MS     10000u

typedef struct {
    bool active[ALERT_EXPIRY_SLOTS];
    uint32_t last_ms[ALERT_EXPIRY_SLOTS];   // ultima vez que se oyo
} alert_expiry_t;

void alert_expiry_init(alert_expiry_t *e);

// Se llama con cada clasificacion: active = la alerta slot sigue sonando (reinicia su cuenta).
// now_ms en milisegundos; solo importan las diferencias.
void alert_expiry_update(alert_expiry_t *e, int slot, bool active, uint32_t now_ms);

// Se llama cada cierto tiempo. true una sola vez, cuando la alerta slot lleva ALERT_EXPIRY_MS sin
// oirse: es el momento de quitarla de la pantalla.
bool alert_expiry_check(alert_expiry_t *e, int slot, uint32_t now_ms);

#ifdef __cplusplus
}
#endif

#endif // ALERT_EXPIRY_H
