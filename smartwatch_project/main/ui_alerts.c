#include "ui_alerts.h"
#include "alert_catalog.h"
#include "alert_module.h"
#include "ui_notification.h"
#include "screen_message.h"
#include "alert_expiry.h"

// Cada cuanto se revisa si alguna alerta dejo de oirse.
#define CHECK_PERIOD_MS 250

extern const lv_font_t fa_icons_32;

// La alarma sin clase ocupa el lugar siguiente al ultimo del catalogo.
#define ALARM_SLOT  ALERT_CATALOG_MAX
// Prioridad del texto: LOW 2, alarma 3, MEDIUM 4, HIGH 6.
#define CLASS_PRIORITY(level)  ((level) * 2)
#define ALARM_PRIORITY         (CLASS_PRIORITY(ALERT_LOW) + 1)

_Static_assert(ALARM_SLOT < SCREEN_MESSAGE_ALERT_SLOTS, "screen_message: subir SCREEN_MESSAGE_ALERT_SLOTS");
_Static_assert(ALARM_SLOT < ALERT_EXPIRY_SLOTS, "alert_expiry: subir ALERT_EXPIRY_SLOTS");

// Un icono por cada clase del catalogo, con el mismo indice.
static lv_obj_t * alert_icons[ALERT_CATALOG_MAX];
static alert_expiry_t expiry;

static void update_alert_text(size_t idx, alert_level_t level)
{
    if (level >= ALERT_LOW && level <= ALERT_HIGH) {
        ui_notification_set_alert((int)idx, CLASS_PRIORITY(level), alert_catalog_get(idx)->msg[level - ALERT_LOW]);
    } else {
        ui_notification_set_alert((int)idx, 0, NULL);
    }
}

static void set_alert_icon_style(lv_obj_t *icon, alert_level_t level)
{
    switch (level) {
        case ALERT_HIGH:
            lv_obj_set_style_text_color(icon, lv_color_hex(0xFF0000), LV_PART_MAIN);
            lv_obj_set_style_text_opa(icon, LV_OPA_COVER, LV_PART_MAIN);
            break;
        case ALERT_MEDIUM:
            lv_obj_set_style_text_color(icon, lv_color_hex(0xFFFFFF), LV_PART_MAIN);
            lv_obj_set_style_text_opa(icon, LV_OPA_COVER, LV_PART_MAIN);
            break;
        case ALERT_LOW:
            lv_obj_set_style_text_color(icon, lv_color_hex(0x660066), LV_PART_MAIN);
            lv_obj_set_style_text_opa(icon, LV_OPA_COVER, LV_PART_MAIN);
            break;
        default: // NONE - a la escucha
            lv_obj_set_style_text_color(icon, lv_color_hex(0x660066), LV_PART_MAIN);
            lv_obj_set_style_text_opa(icon, LV_OPA_10, LV_PART_MAIN);
            break;
    }
}

static void show_level(size_t idx, alert_level_t level)
{
    set_alert_icon_style(alert_icons[idx], level);
    update_alert_text(idx, level);
}

// En silencio no llegan clasificaciones: las alertas que ya no se oyen se quitan aqui.
static void on_check(lv_timer_t *timer)
{
    (void)timer;
    for (size_t i = 0; i < alert_catalog_count(); i++) {
        if (alert_expiry_check(&expiry, (int)i, lv_tick_get())) {
            show_level(i, ALERT_NONE);
        }
    }
    if (alert_expiry_check(&expiry, ALARM_SLOT, lv_tick_get())) {
        ui_notification_set_alert(ALARM_SLOT, 0, NULL);
    }
}

void ui_alerts_create(lv_obj_t *scr, lv_obj_t *anchor)
{
    alert_expiry_init(&expiry);

    // Un icono por clase del catalogo, en fila: el primero junto al ancla y cada uno
    // a continuacion del anterior.
    for (size_t i = 0; i < alert_catalog_count(); i++) {
        lv_obj_t *icon = lv_label_create(scr);
        lv_obj_set_style_text_font(icon, &fa_icons_32, LV_PART_MAIN);
        lv_obj_set_style_text_color(icon, lv_color_hex(0x660066), LV_PART_MAIN);
        lv_obj_set_style_text_opa(icon, LV_OPA_10, LV_PART_MAIN);
        lv_label_set_text(icon, alert_catalog_get(i)->glyph);
        if (i == 0) lv_obj_align_to(icon, anchor, LV_ALIGN_OUT_RIGHT_MID, -20, 0);
        else        lv_obj_align_to(icon, alert_icons[i - 1], LV_ALIGN_OUT_RIGHT_MID, 35, 0);
        alert_icons[i] = icon;
    }

    lv_timer_create(on_check, CHECK_PERIOD_MS, NULL);
}

void ui_alerts_show_alarm(const char *text)
{
    alert_expiry_update(&expiry, ALARM_SLOT, true, lv_tick_get());
    ui_notification_set_alert(ALARM_SLOT, ALARM_PRIORITY, text);
}

void ui_alerts_update(const char *label, int level)
{
    int idx = alert_catalog_index_of(label);
    if (idx >= 0) {
       alert_expiry_update(&expiry, idx, level != ALERT_NONE, lv_tick_get());
       show_level((size_t)idx, (alert_level_t)level);
    }
}
