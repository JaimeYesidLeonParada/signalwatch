#ifndef SCREEN_MESSAGE_H
#define SCREEN_MESSAGE_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// Que texto de aviso se muestra en la pantalla principal: logica pura, sin LVGL. Solo hay sitio
// para uno, y se elige asi:
//   1. La alerta activa de mayor nivel. Se queda mientras su nivel no baje a 0; con dos del mismo
//      nivel sigue la que ya se estaba mostrando.
//   2. Si no hay alertas, el aviso suelto ("Ruido fuerte cerca!"), que se borra solo.
// Asi un ruido fuerte nunca tapa una alerta.

#define SCREEN_MESSAGE_ALERT_SLOTS      9
#define SCREEN_MESSAGE_NOTICE_LEN       48

// Cuanto dura en pantalla un aviso suelto.
#define SCREEN_MESSAGE_NOTICE_MS        15000u

typedef struct {
    int alert_level[SCREEN_MESSAGE_ALERT_SLOTS];         // 0 = sin alerta
    const char *alert_text[SCREEN_MESSAGE_ALERT_SLOTS];
    int shown_alert;                                     // la de mayor nivel
    char notice[SCREEN_MESSAGE_NOTICE_LEN];              // "" = sin aviso
    uint32_t notice_ms;                                  // cuando llego
} screen_message_t;

void screen_message_init(screen_message_t *m);

// Nivel actual de la alerta slot (0 = ninguna, mas alto = mas segura) y su texto, que no se copia:
// tiene que seguir existiendo. Se puede repetir el mismo nivel sin efecto. Una alerta que sube
// descarta el aviso suelto que hubiera.
void screen_message_set_alert(screen_message_t *m, int slot, int level, const char *text);

// Aviso suelto que se borra solo a los SCREEN_MESSAGE_NOTICE_MS. Uno nuevo reemplaza al anterior
// y reinicia la cuenta. now_ms en milisegundos; solo importan las diferencias.
void screen_message_set_notice(screen_message_t *m, const char *text, uint32_t now_ms);

// Texto que toca mostrar en now_ms; "" si no hay ninguno. Hay que llamarla cada cierto tiempo
// para que el aviso suelto se borre.
const char *screen_message_get(screen_message_t *m, uint32_t now_ms);

#ifdef __cplusplus
}
#endif

#endif // SCREEN_MESSAGE_H
