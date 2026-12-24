#ifndef UI_NOTIFICATION_H
#define UI_NOTIFICATION_H

#include "lvgl.h"

// Texto de aviso de la pantalla principal. Que texto toca lo decide screen_message (logica pura);
// aqui solo se dibuja. Todo se llama con el lock de LVGL tomado.

// Crea el texto (vacio) en la pantalla scr. Va antes que las demas.
void ui_notification_create(lv_obj_t *scr);

// Aviso suelto: se borra solo a los 15 s y no tapa una alerta activa.
void ui_notification_show_text(const char *text);

// Nivel de la alerta slot (0 = ninguna) y su texto, que no se copia.
void ui_notification_set_alert(int slot, int level, const char *text);

#endif // UI_NOTIFICATION_H
