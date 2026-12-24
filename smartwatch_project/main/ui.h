#ifndef UI_H
#define UI_H

#include <stdbool.h>
#include "lvgl.h"
#include "time_source.h"
#include "display_power.h"

#ifdef __cplusplus
extern "C" {
#endif

// Crea los widgets, la cola y ui_task sobre un display ya inicializado (ver display_hw_init).
void ui_start(lv_disp_t *display);

// Conecta de donde lee la hora la pantalla de ajustes (la llama app_init.c una vez que el RTC existe).
// Mientras no se conecte, los ajustes muestran la hora por defecto.
void ui_set_time_source(time_source_t source);

// Conecta a donde se guarda la hora que el usuario termina de editar (la llama app_init.c).
// Mientras no se conecte, guardar falla y los ajustes muestran un aviso.
void ui_set_time_sink(time_sink_t sink);

// Conecta como se enciende y apaga la pantalla (la llama app_init.c). Mientras no se conecte,
// la pantalla no se apaga sola.
void ui_set_display_power(display_power_t power);

// Que se hace cuando se pulsa un boton con la pantalla ya encendida (la conecta app_init.c; por
// ejemplo una vibracion corta). Con la pantalla apagada el boton solo la enciende y esto no se
// llama. Se llama desde el hilo de LVGL.
void ui_set_button_feedback(void (*feedback)(void));

// Misma firma que rtc_clock_cb_t. dow: 0=domingo; si valid es false se muestra la hora en 12:00 y sin fecha.
void ui_post_clock_msg(int hour, int min, int dow, int day, int month, bool valid);
void ui_post_battery_msg(int bat_pct, bool is_charging);
void ui_post_inference_msg(const char *label, float confidence);
void ui_post_audio_level_msg(int level_pct);
void ui_post_alert_icon_msg(const char *label, int level); 
void ui_post_notification_msg(const char *text);
// Suena una alarma que el modelo no distingue. text no se copia: tiene que seguir existiendo.
void ui_post_alarm_msg(const char *text);

// Pide que la pantalla este encendida (si estaba apagada por inactividad se enciende).
void ui_post_wake_msg(void);

// Se pulso un boton fisico: enciende la pantalla si estaba apagada, o da el feedback del boton.
void ui_post_button_msg(void);

#ifdef __cplusplus
}
#endif

#endif // UI_H