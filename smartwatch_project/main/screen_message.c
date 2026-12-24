#include "screen_message.h"
#include <stddef.h>
#include <string.h>

void screen_message_init(screen_message_t *m)
{
    memset(m, 0, sizeof(*m));
}

void screen_message_set_alert(screen_message_t *m, int slot, int level, const char *text)
{
    if (slot < 0 || slot >= SCREEN_MESSAGE_ALERT_SLOTS) return;

    if (level > m->alert_level[slot]) m->notice[0] = '\0';
    m->alert_level[slot] = level;
    m->alert_text[slot] = text;

    for (int i = 0; i < SCREEN_MESSAGE_ALERT_SLOTS; i++) {
        if (m->alert_level[i] > m->alert_level[m->shown_alert]) m->shown_alert = i;
    }
}

void screen_message_set_notice(screen_message_t *m, const char *text, uint32_t now_ms)
{
    strncpy(m->notice, text, sizeof(m->notice) - 1);
    m->notice[sizeof(m->notice) - 1] = '\0';
    m->notice_ms = now_ms;
}

const char *screen_message_get(screen_message_t *m, uint32_t now_ms)
{
    // La resta sin signo es correcta aunque now_ms haya dado la vuelta. Se borra (en vez de solo
    // ocultarse) para que no reaparezca cuando el contador de 32 bits de la vuelta.
    if ((uint32_t)(now_ms - m->notice_ms) >= SCREEN_MESSAGE_NOTICE_MS) m->notice[0] = '\0';

    if (m->alert_level[m->shown_alert] > 0 && m->alert_text[m->shown_alert] != NULL) {
        return m->alert_text[m->shown_alert];
    }
    return m->notice;
}
