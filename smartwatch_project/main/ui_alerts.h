#ifndef UI_ALERTS_H
#define UI_ALERTS_H

#include "lvgl.h"

// Crea un icono por clase del catalogo, en fila a la derecha de anchor.
void ui_alerts_create(lv_obj_t *scr, lv_obj_t *anchor);

// Cambia el estilo del icono de la clase label y su texto de aviso. Si la alerta pasa 10 s sin
// repetirse, el icono y el texto se quitan solos.
// Solo se llama desde ui_task, con el lock de LVGL tomado.
void ui_alerts_update(const char *label, int level);

// Suena una alarma sin clase del catalogo: solo texto, sin icono. Va por delante de los "Posible..."
// y por detras de las alertas de clase mas seguras. Tambien se quita sola a los 10 s.
void ui_alerts_show_alarm(const char *text);

#endif // UI_ALERTS_H
