#include "alert_expiry.h"
#include <string.h>

static bool valid_slot(int slot)
{
    return slot >= 0 && slot < ALERT_EXPIRY_SLOTS;
}

void alert_expiry_init(alert_expiry_t *e)
{
    memset(e, 0, sizeof(*e));
}

void alert_expiry_update(alert_expiry_t *e, int slot, bool active, uint32_t now_ms)
{
    if (!valid_slot(slot)) return;
    e->active[slot] = active;
    e->last_ms[slot] = now_ms;
}

bool alert_expiry_check(alert_expiry_t *e, int slot, uint32_t now_ms)
{
    if (!valid_slot(slot) || !e->active[slot]) return false;
    // La resta sin signo es correcta aunque now_ms haya dado la vuelta.
    if ((uint32_t)(now_ms - e->last_ms[slot]) < ALERT_EXPIRY_MS) return false;
    e->active[slot] = false;
    return true;
}
