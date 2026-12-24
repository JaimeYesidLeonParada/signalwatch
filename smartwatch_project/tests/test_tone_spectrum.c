#include "unity.h"
#include "tone_spectrum.h"
#include <math.h>
#include <stdlib.h>

static int16_t audio[TONE_FRAME_SAMPLES];
static tone_frame_t frame;

void setUp(void) { tone_spectrum_init(); }
void tearDown(void) {}

static void make_tone(double hz, double amplitude)
{
    for (int i = 0; i < TONE_FRAME_SAMPLES; i++) {
        audio[i] = (int16_t)lround(amplitude * sin(6.283185307 * hz * i / 16000.0));
    }
}

static void test_finds_the_frequency_of_a_beep(void)
{
    const int hz[] = { 1000, 2000, 3000, 4500 };
    for (int i = 0; i < 4; i++) {
        make_tone(hz[i], 3000);
        tone_spectrum_analyze(audio, &frame);
        TEST_ASSERT_INT_WITHIN(1, hz[i] / 31.25, frame.tone);
    }
}

static void test_silence_has_no_tone(void)
{
    make_tone(3000, 0);
    tone_spectrum_analyze(audio, &frame);
    TEST_ASSERT_EQUAL(TONE_NONE, frame.tone);
}

static void test_noise_has_no_tone(void)
{
    srand(1);
    for (int i = 0; i < TONE_FRAME_SAMPLES; i++) audio[i] = (int16_t)(rand() % 6001 - 3000);
    tone_spectrum_analyze(audio, &frame);
    TEST_ASSERT_EQUAL(TONE_NONE, frame.tone);
}

// El zumbido del motor y los graves no son un pitido.
static void test_tone_below_the_range_is_ignored(void)
{
    make_tone(200, 3000);
    tone_spectrum_analyze(audio, &frame);
    TEST_ASSERT_EQUAL(TONE_NONE, frame.tone);
}

// Al maximo volumen los enteros no se desbordan.
static void test_full_scale_does_not_overflow(void)
{
    make_tone(3000, 32767);
    tone_spectrum_analyze(audio, &frame);
    TEST_ASSERT_EQUAL(96, frame.tone);
}

// La mitad de amplitud son 6 dB menos.
static void test_level_follows_the_volume(void)
{
    make_tone(3000, 8000);
    tone_spectrum_analyze(audio, &frame);
    int loud = frame.level[96];
    make_tone(3000, 4000);
    tone_spectrum_analyze(audio, &frame);
    TEST_ASSERT_INT_WITHIN(TONE_DB(1), TONE_DB(6), loud - frame.level[96]);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_finds_the_frequency_of_a_beep);
    RUN_TEST(test_silence_has_no_tone);
    RUN_TEST(test_noise_has_no_tone);
    RUN_TEST(test_tone_below_the_range_is_ignored);
    RUN_TEST(test_full_scale_does_not_overflow);
    RUN_TEST(test_level_follows_the_volume);
    return UNITY_END();
}
