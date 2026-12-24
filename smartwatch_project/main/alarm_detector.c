#include "alarm_detector.h"
#include "alarm_pattern.h"
#include "tone_spectrum.h"
#include <stddef.h>
#include <string.h>

#define NOTIFY_EVERY_FRAMES  31     // ~1 s

static alarm_detector_cb_t alarm_cb;
static alarm_pattern_t pattern;
static tone_frame_t frame;
static int16_t pending[TONE_FRAME_SAMPLES];
static int pending_count;
static int frames_since_notify;

void alarm_detector_init(alarm_detector_cb_t on_alarm)
{
    alarm_cb = on_alarm;
    pending_count = 0;
    frames_since_notify = NOTIFY_EVERY_FRAMES;
    tone_spectrum_init();
    alarm_pattern_init(&pattern);
}

static void process_frame(void)
{
    tone_spectrum_analyze(pending, &frame);
    bool alarm = alarm_pattern_add(&pattern, &frame);

    if (frames_since_notify < NOTIFY_EVERY_FRAMES) frames_since_notify++;
    if (alarm && frames_since_notify >= NOTIFY_EVERY_FRAMES) {
        frames_since_notify = 0;
        if (alarm_cb != NULL) alarm_cb();
    }
}

void alarm_detector_on_chunk(const int16_t *samples, int n)
{
    while (n > 0) {
        int take = TONE_FRAME_SAMPLES - pending_count;
        if (take > n) take = n;
        memcpy(&pending[pending_count], samples, (size_t)take * sizeof(int16_t));
        pending_count += take;
        samples += take;
        n -= take;
        if (pending_count == TONE_FRAME_SAMPLES) {
            process_frame();
            pending_count = 0;
        }
    }
}
