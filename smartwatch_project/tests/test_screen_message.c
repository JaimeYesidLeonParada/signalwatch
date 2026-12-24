#include "unity.h"
#include "screen_message.h"
#include <string.h>

static screen_message_t m;

void setUp(void) { screen_message_init(&m); }
void tearDown(void) {}

static void test_starts_empty(void)
{
    TEST_ASSERT_EQUAL_STRING("", screen_message_get(&m, 0));
}

static void test_notice_disappears_after_15_seconds(void)
{
    screen_message_set_notice(&m, "ruido", 1000);
    TEST_ASSERT_EQUAL_STRING("ruido", screen_message_get(&m, 1000));
    TEST_ASSERT_EQUAL_STRING("ruido", screen_message_get(&m, 15999));
    TEST_ASSERT_EQUAL_STRING("", screen_message_get(&m, 16000));
}

static void test_new_notice_restarts_the_countdown(void)
{
    screen_message_set_notice(&m, "ruido", 0);
    screen_message_set_notice(&m, "ruido", 10000);
    TEST_ASSERT_EQUAL_STRING("ruido", screen_message_get(&m, 24999));
    TEST_ASSERT_EQUAL_STRING("", screen_message_get(&m, 25000));
}

// El contador de 32 bits da la vuelta cada ~49 dias.
static void test_notice_survives_the_counter_wrap_around(void)
{
    screen_message_set_notice(&m, "ruido", 0xFFFFFFFFu - 999u);
    TEST_ASSERT_EQUAL_STRING("ruido", screen_message_get(&m, 13999));   // pasaron 14999 ms
    TEST_ASSERT_EQUAL_STRING("", screen_message_get(&m, 14000));        // pasaron 15000 ms
}

static void test_long_notice_is_truncated(void)
{
    char text[SCREEN_MESSAGE_NOTICE_LEN + 20];
    memset(text, 'a', sizeof(text) - 1);
    text[sizeof(text) - 1] = '\0';
    screen_message_set_notice(&m, text, 0);
    TEST_ASSERT_EQUAL(SCREEN_MESSAGE_NOTICE_LEN - 1, strlen(screen_message_get(&m, 0)));
}

// A diferencia del aviso suelto, la alerta no caduca: la quita quien la puso.
static void test_alert_stays_until_its_level_drops_to_zero(void)
{
    screen_message_set_alert(&m, 1, 2, "alerta");
    TEST_ASSERT_EQUAL_STRING("alerta", screen_message_get(&m, 60000));
    screen_message_set_alert(&m, 1, 0, NULL);
    TEST_ASSERT_EQUAL_STRING("", screen_message_get(&m, 60000));
}

static void test_alert_text_follows_its_level(void)
{
    screen_message_set_alert(&m, 0, 3, "alta");
    screen_message_set_alert(&m, 0, 1, "baja");
    TEST_ASSERT_EQUAL_STRING("baja", screen_message_get(&m, 0));
}

static void test_highest_alert_is_shown(void)
{
    screen_message_set_alert(&m, 0, 1, "baja");
    screen_message_set_alert(&m, 2, 3, "alta");
    screen_message_set_alert(&m, 1, 2, "media");
    TEST_ASSERT_EQUAL_STRING("alta", screen_message_get(&m, 0));
}

static void test_equal_alerts_keep_the_one_already_shown(void)
{
    screen_message_set_alert(&m, 2, 3, "primera");
    screen_message_set_alert(&m, 0, 3, "segunda");
    TEST_ASSERT_EQUAL_STRING("primera", screen_message_get(&m, 0));
}

// Que una clase se apague no borra el texto de otra que sigue activa.
static void test_when_an_alert_ends_the_other_active_one_is_shown(void)
{
    screen_message_set_alert(&m, 0, 3, "ambulancia");
    screen_message_set_alert(&m, 2, 2, "fuego");
    screen_message_set_alert(&m, 0, 0, NULL);
    TEST_ASSERT_EQUAL_STRING("fuego", screen_message_get(&m, 0));
}

static void test_notice_does_not_cover_an_active_alert(void)
{
    screen_message_set_alert(&m, 2, 3, "fuego");
    screen_message_set_notice(&m, "ruido", 0);
    TEST_ASSERT_EQUAL_STRING("fuego", screen_message_get(&m, 0));
    TEST_ASSERT_EQUAL_STRING("fuego", screen_message_get(&m, 20000));
}

// La alerta de un sonido anterior sigue puesta hasta la siguiente clasificacion: el aviso que
// llego mientras tanto se ve en cuanto ella se quita.
static void test_notice_is_shown_when_the_old_alert_ends(void)
{
    screen_message_set_alert(&m, 2, 3, "fuego");
    screen_message_set_notice(&m, "ruido", 0);
    screen_message_set_alert(&m, 2, 0, NULL);
    TEST_ASSERT_EQUAL_STRING("ruido", screen_message_get(&m, 1000));
}

static void test_new_alert_discards_the_notice(void)
{
    screen_message_set_notice(&m, "ruido", 0);
    screen_message_set_alert(&m, 0, 1, "alerta");
    TEST_ASSERT_EQUAL_STRING("alerta", screen_message_get(&m, 1000));
    screen_message_set_alert(&m, 0, 0, NULL);
    TEST_ASSERT_EQUAL_STRING("", screen_message_get(&m, 2000));
}

// Cada clasificacion repite el nivel de todas las clases, casi siempre 0.
static void test_repeating_level_zero_keeps_the_notice(void)
{
    screen_message_set_notice(&m, "ruido", 0);
    screen_message_set_alert(&m, 0, 0, NULL);
    screen_message_set_alert(&m, 1, 0, NULL);
    TEST_ASSERT_EQUAL_STRING("ruido", screen_message_get(&m, 1000));
}

static void test_slot_out_of_range_is_ignored(void)
{
    screen_message_set_alert(&m, -1, 3, "alerta");
    screen_message_set_alert(&m, SCREEN_MESSAGE_ALERT_SLOTS, 3, "alerta");
    TEST_ASSERT_EQUAL_STRING("", screen_message_get(&m, 0));
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_starts_empty);
    RUN_TEST(test_notice_disappears_after_15_seconds);
    RUN_TEST(test_new_notice_restarts_the_countdown);
    RUN_TEST(test_notice_survives_the_counter_wrap_around);
    RUN_TEST(test_long_notice_is_truncated);
    RUN_TEST(test_alert_stays_until_its_level_drops_to_zero);
    RUN_TEST(test_alert_text_follows_its_level);
    RUN_TEST(test_highest_alert_is_shown);
    RUN_TEST(test_equal_alerts_keep_the_one_already_shown);
    RUN_TEST(test_when_an_alert_ends_the_other_active_one_is_shown);
    RUN_TEST(test_notice_does_not_cover_an_active_alert);
    RUN_TEST(test_notice_is_shown_when_the_old_alert_ends);
    RUN_TEST(test_new_alert_discards_the_notice);
    RUN_TEST(test_repeating_level_zero_keeps_the_notice);
    RUN_TEST(test_slot_out_of_range_is_ignored);
    return UNITY_END();
}
