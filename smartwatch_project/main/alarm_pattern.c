#include "alarm_pattern.h"
#include <stdlib.h>
#include <string.h>

// Los pitidos de menos de 1500 Hz no cuentan: ahi estan la voz y casi toda la musica.
#define MIN_TONE              48
#define TONE_TOLERANCE        1        // bandas
#define BEEP_MAX_GAP          2        // tramos perdidos dentro de un pitido
#define BEEP_MIN_FRAMES       3        // ~100 ms
#define BEEP_MAX_FRAMES       60       // ~2 s
#define PATTERN_MAX_FRAMES    375      // 12 s: los pitidos mas viejos no cuentan
#define MIN_PERIOD_FRAMES     6        // ~200 ms entre el inicio de dos pitidos
#define OFF_MAX_FRAMES        8        // tramos que se miran despues de un pitido
#define OFF_DROP              TONE_DB(8)    // cuanto baja el tono entre pitidos
#define BEEP_LEVEL_SPREAD     TONE_DB(10)   // diferencia de volumen entre pitidos de una alarma
#define STEADY_MIN_FRAMES     (ALARM_STEADY_FRAMES * 8 / 10)

void alarm_pattern_init(alarm_pattern_t *p)
{
    memset(p, 0, sizeof(*p));
}

static bool same_tone(int a, int b)
{
    return abs(a - b) <= TONE_TOLERANCE;
}

// Iguales salvo un tramo (la resolucion de la medida) o el porcentaje pct del valor de referencia.
static bool similar(int a, int b, int reference, int pct)
{
    int diff = abs(a - b);
    return diff <= 1 || diff * 100 <= reference * pct;
}

static int band_level(const tone_frame_t *f, int tone)
{
    int best = f->level[tone];
    for (int i = tone - 1; i <= tone + 1; i++) {
        if (i >= 0 && i < TONE_BINS && f->level[i] > best) best = f->level[i];
    }
    return best;
}

// 4 pitidos -> 3 pasos entre inicios. Al menos la mitad deben ser "cortos" e iguales; los demas son
// pausas entre grupos, tambien iguales entre si y no mucho mas largas.
static bool regular_rhythm(alarm_beep_t *const *b)
{
    int step[ALARM_BEEPS_NEEDED - 1];
    int shortest = INT16_MAX;
    for (int i = 0; i < ALARM_BEEPS_NEEDED - 1; i++) {
        step[i] = (int)(b[i + 1]->start - b[i]->start);
        if (step[i] < shortest) shortest = step[i];
    }
    if (shortest < MIN_PERIOD_FRAMES) return false;

    int short_count = 0, pause_min = INT16_MAX, pause_max = 0;
    for (int i = 0; i < ALARM_BEEPS_NEEDED - 1; i++) {
        if (similar(step[i], shortest, shortest, 15)) {
            short_count++;
        } else {
            if (step[i] < pause_min) pause_min = step[i];
            if (step[i] > pause_max) pause_max = step[i];
        }
    }
    if (short_count < ALARM_BEEPS_NEEDED / 2) return false;
    return pause_max == 0 || (pause_max <= 5 * shortest && similar(pause_max, pause_min, pause_max, 12));
}

static bool turns_off_between(alarm_beep_t *const *b)
{
    int on_min = INT16_MAX, on_max = 0, off_max = 0;
    for (int i = 0; i < ALARM_BEEPS_NEEDED; i++) {
        int on = b[i]->level_sum / b[i]->on_frames;
        if (on < on_min) on_min = on;
        if (on > on_max) on_max = on;
        if (i < ALARM_BEEPS_NEEDED - 1 && b[i]->off_frames > 0) {
            int off = b[i]->off_sum / b[i]->off_frames;
            if (off > off_max) off_max = off;
        }
    }
    return on_min - off_max >= OFF_DROP && on_max - on_min <= BEEP_LEVEL_SPREAD;
}

// Se acaba de guardar un pitido: busca los anteriores que se le parecen.
static bool check_beeps(alarm_pattern_t *p)
{
    alarm_beep_t *last = &p->beeps[(p->beep_count - 1) % ALARM_PATTERN_HISTORY];
    if (last->tone < MIN_TONE) return false;

    alarm_beep_t *match[ALARM_BEEPS_NEEDED];
    int need = ALARM_BEEPS_NEEDED;
    match[--need] = last;
    int oldest = p->beep_count > ALARM_PATTERN_HISTORY ? p->beep_count - ALARM_PATTERN_HISTORY : 0;
    for (int i = p->beep_count - 2; i >= oldest && need > 0; i--) {
        alarm_beep_t *b = &p->beeps[i % ALARM_PATTERN_HISTORY];
        if (last->start - b->start > PATTERN_MAX_FRAMES) break;
        if (same_tone(b->tone, last->tone) && similar(b->frames, last->frames, last->frames, 40)) {
            match[--need] = b;
        }
    }
    return need == 0 && regular_rhythm(match) && turns_off_between(match);
}

static bool add_to_beeps(alarm_pattern_t *p, const tone_frame_t *f)
{
    bool found = false;
    bool continues = p->in_beep && f->tone != TONE_NONE && same_tone(f->tone, p->current.tone);

    if (continues) {
        p->last_tone_frame = p->frame;
    } else if (p->in_beep && p->frame - p->last_tone_frame > BEEP_MAX_GAP) {
        p->in_beep = false;
        p->current.frames = (int16_t)(p->last_tone_frame - p->current.start + 1);
        if (p->current.frames >= BEEP_MIN_FRAMES && p->current.frames <= BEEP_MAX_FRAMES) {
            p->beeps[p->beep_count++ % ALARM_PATTERN_HISTORY] = p->current;
            found = check_beeps(p);
        }
    }
    if (!p->in_beep && f->tone != TONE_NONE) {
        p->in_beep = true;
        memset(&p->current, 0, sizeof(p->current));
        p->current.start = p->last_tone_frame = p->frame;
        p->current.tone = (uint8_t)f->tone;
    }
    if (p->in_beep && p->last_tone_frame == p->frame) {
        p->current.level_sum += band_level(f, p->current.tone);
        p->current.on_frames++;
    }

    // Nivel de la banda de cada pitido reciente despues de que termino, hasta que vuelva a sonar.
    int stored = p->beep_count < ALARM_PATTERN_HISTORY ? p->beep_count : ALARM_PATTERN_HISTORY;
    for (int i = 0; i < stored; i++) {
        alarm_beep_t *b = &p->beeps[i];
        if (b->off_done) continue;
        if (b->off_frames > 0 && f->tone != TONE_NONE && same_tone(f->tone, b->tone)) {
            b->off_done = true;
            continue;
        }
        b->off_sum += band_level(f, b->tone);
        if (++b->off_frames >= OFF_MAX_FRAMES) b->off_done = true;
    }
    return found;
}

static bool add_to_steady(alarm_pattern_t *p, int tone)
{
    uint8_t *slot = &p->steady_ring[p->frame % ALARM_STEADY_FRAMES];
    if (*slot != 0) p->steady_hist[*slot]--;
    *slot = tone == TONE_NONE ? 0 : (uint8_t)tone;     // el tono nunca es la banda 0
    if (*slot == 0) return false;
    p->steady_hist[tone]++;
    if (tone < MIN_TONE) return false;
    return p->steady_hist[tone - 1] + p->steady_hist[tone] + p->steady_hist[tone + 1] >= STEADY_MIN_FRAMES;
}

bool alarm_pattern_add(alarm_pattern_t *p, const tone_frame_t *f)
{
    bool beeps = add_to_beeps(p, f);
    bool steady = add_to_steady(p, f->tone);
    p->frame++;
    return beeps || steady;
}
