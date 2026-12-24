#include "ui_notification.h"
#include "screen_message.h"
#include <string.h>

// Cada cuanto se revisa si hay que borrar el aviso suelto.
#define CHECK_PERIOD_MS 250

static lv_obj_t *notification_label;
static screen_message_t message;

static void refresh(void)
{
    const char *text = screen_message_get(&message, lv_tick_get());
    // Solo si cambia, para no redibujar lo mismo en cada revision.
    if (strcmp(text, lv_label_get_text(notification_label)) != 0) {
        lv_label_set_text(notification_label, text);
    }
}

static void on_check(lv_timer_t *timer)
{
    (void)timer;
    refresh();
}

void ui_notification_create(lv_obj_t *scr)
{
    screen_message_init(&message);

    // Entre el reloj y la fila de iconos; los textos largos ocupan dos lineas.
    notification_label = lv_label_create(scr);
    lv_obj_set_style_text_color(notification_label, lv_color_hex(0xFFFFFF), LV_PART_MAIN);
    lv_label_set_long_mode(notification_label, LV_LABEL_LONG_WRAP);
    lv_obj_set_style_text_align(notification_label, LV_TEXT_ALIGN_CENTER, LV_PART_MAIN);
    lv_obj_set_width(notification_label, 240);
    lv_obj_align(notification_label, LV_ALIGN_CENTER, 0, 20);
    lv_label_set_text(notification_label, "");

    lv_timer_create(on_check, CHECK_PERIOD_MS, NULL);
}

void ui_notification_show_text(const char *text)
{
    screen_message_set_notice(&message, text, lv_tick_get());
    refresh();
}

void ui_notification_set_alert(int slot, int level, const char *text)
{
    screen_message_set_alert(&message, slot, level, text);
    refresh();
}
