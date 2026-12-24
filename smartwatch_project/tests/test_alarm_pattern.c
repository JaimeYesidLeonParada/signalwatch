#include "unity.h"
#include "alarm_pattern.h"

#define HIGH_TONE 100     // 3125 Hz
#define LOW_TONE  30      // 937 Hz
#define LOUD      6000
#define QUIET     3000

static alarm_pattern_t p;

void setUp(void) { alarm_pattern_init(&p); }
void tearDown(void) {}

// Agrega frames tramos con ese tono (o sin tono) y devuelve cuantas veces aviso. Con tono, el resto
// de bandas queda en QUIET; sin tono, todas quedan en rest_level.
static int add(int tone, int frames, int rest_level)
{
    tone_frame_t f;
    f.tone = tone;
    for (int i = 0; i < TONE_BINS; i++) f.level[i] = (int16_t)(tone == TONE_NONE ? rest_level : QUIET);
    if (tone != TONE_NONE) f.level[tone] = LOUD;
    int hits = 0;
    for (int i = 0; i < frames; i++) hits += alarm_pattern_add(&p, &f);
    return hits;
}

static int beep(int tone, int on, int off)
{
    return add(tone, on, 0) + add(TONE_NONE, off, QUIET);
}

static void test_warns_on_the_fourth_regular_beep(void)
{
    TEST_ASSERT_EQUAL(0, beep(HIGH_TONE, 16, 16));
    TEST_ASSERT_EQUAL(0, beep(HIGH_TONE, 16, 16));
    TEST_ASSERT_EQUAL(0, beep(HIGH_TONE, 16, 16));
    TEST_ASSERT_EQUAL(1, beep(HIGH_TONE, 16, 16));
}

static void test_keeps_warning_while_the_beeps_go_on(void)
{
    int hits = 0;
    for (int i = 0; i < 10; i++) hits += beep(HIGH_TONE, 16, 16);
    TEST_ASSERT_EQUAL(7, hits);
}

// Patron de los detectores de humo: tres pitidos y una pausa.
static void test_groups_of_three_with_a_pause_are_an_alarm(void)
{
    int hits = 0;
    for (int group = 0; group < 2; group++) {
        hits += beep(HIGH_TONE, 16, 16);
        hits += beep(HIGH_TONE, 16, 16);
        hits += beep(HIGH_TONE, 16, 47);
    }
    TEST_ASSERT_EQUAL(3, hits);
}

static void test_irregular_beeps_are_not_an_alarm(void)
{
    const int off[] = { 10, 40, 22, 60, 14, 33 };
    int hits = 0;
    for (int i = 0; i < 6; i++) hits += beep(HIGH_TONE, 10, off[i]);
    TEST_ASSERT_EQUAL(0, hits);
}

static void test_beeps_of_different_tones_are_not_an_alarm(void)
{
    int hits = 0;
    for (int i = 0; i < 10; i++) hits += beep(HIGH_TONE + 5 * i, 16, 16);
    TEST_ASSERT_EQUAL(0, hits);
}

// Notas de musica: el tono "vuelve a empezar" pero nunca se apaga del todo.
static void test_a_tone_that_does_not_turn_off_is_not_a_beep(void)
{
    int hits = 0;
    for (int i = 0; i < 10; i++) hits += add(HIGH_TONE, 16, 0) + add(TONE_NONE, 16, LOUD - TONE_DB(4));
    TEST_ASSERT_EQUAL(0, hits);
}

static void test_low_tones_are_ignored(void)
{
    int hits = 0;
    for (int i = 0; i < 10; i++) hits += beep(LOW_TONE, 16, 16);
    hits += add(LOW_TONE, 2 * ALARM_STEADY_FRAMES, 0);
    TEST_ASSERT_EQUAL(0, hits);
}

static void test_steady_tone_is_an_alarm_after_about_four_seconds(void)
{
    TEST_ASSERT_EQUAL(0, add(HIGH_TONE, 120, 0));
    TEST_ASSERT_GREATER_THAN(0, add(HIGH_TONE, 40, 0));
}

static void test_steady_alarm_ends_with_the_tone(void)
{
    add(HIGH_TONE, 300, 0);
    add(TONE_NONE, 60, QUIET);
    TEST_ASSERT_EQUAL(0, add(TONE_NONE, 200, QUIET));
}

// Un tramo perdido dentro del pitido no lo parte en dos.
static void test_a_short_dropout_does_not_split_a_beep(void)
{
    int hits = 0;
    for (int i = 0; i < 4; i++) hits += add(HIGH_TONE, 8, 0) + add(TONE_NONE, 1, QUIET) + beep(HIGH_TONE, 8, 16);
    TEST_ASSERT_EQUAL(1, hits);
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_warns_on_the_fourth_regular_beep);
    RUN_TEST(test_keeps_warning_while_the_beeps_go_on);
    RUN_TEST(test_groups_of_three_with_a_pause_are_an_alarm);
    RUN_TEST(test_irregular_beeps_are_not_an_alarm);
    RUN_TEST(test_beeps_of_different_tones_are_not_an_alarm);
    RUN_TEST(test_a_tone_that_does_not_turn_off_is_not_a_beep);
    RUN_TEST(test_low_tones_are_ignored);
    RUN_TEST(test_steady_tone_is_an_alarm_after_about_four_seconds);
    RUN_TEST(test_steady_alarm_ends_with_the_tone);
    RUN_TEST(test_a_short_dropout_does_not_split_a_beep);
    return UNITY_END();
}
