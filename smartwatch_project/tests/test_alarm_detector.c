#include "unity.h"
#include "alarm_detector.h"
#include <math.h>
#include <stddef.h>

static int calls;
static int position;     // muestra actual, para que el tono no salte entre trozos

static void on_alarm(void) { calls++; }

void setUp(void)
{
    calls = position = 0;
    alarm_detector_init(on_alarm);
}
void tearDown(void) {}

// Audio como el del reloj: trozos de 1000 muestras con un ruido de fondo bajo.
static void play(double hz, int ms)
{
    int left = ms * 16;
    while (left > 0) {
        int16_t chunk[1000];
        int n = left < 1000 ? left : 1000;
        for (int i = 0; i < n; i++, position++) {
            double noise = (position * 7919 % 101) - 50;
            chunk[i] = (int16_t)(noise + (hz > 0 ? 4000 * sin(6.283185307 * hz * position / 16000.0) : 0));
        }
        alarm_detector_on_chunk(chunk, n);
        left -= n;
    }
}

static void test_beeping_audio_raises_the_alarm(void)
{
    for (int i = 0; i < 3; i++) { play(3000, 500); play(0, 500); }
    TEST_ASSERT_EQUAL(0, calls);
    play(3000, 500);
    play(0, 500);
    TEST_ASSERT_EQUAL(1, calls);
}

static void test_steady_audio_repeats_the_call_once_per_second(void)
{
    play(3000, 10000);
    TEST_ASSERT_INT_WITHIN(1, 6, calls);     // de los 4 a los 10 s
}

static void test_silence_never_calls(void)
{
    play(0, 20000);
    TEST_ASSERT_EQUAL(0, calls);
}

static void test_missing_callback_is_ignored(void)
{
    alarm_detector_init(NULL);
    play(3000, 6000);
    TEST_ASSERT_EQUAL(0, calls);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_beeping_audio_raises_the_alarm);
    RUN_TEST(test_steady_audio_repeats_the_call_once_per_second);
    RUN_TEST(test_silence_never_calls);
    RUN_TEST(test_missing_callback_is_ignored);
    return UNITY_END();
}
