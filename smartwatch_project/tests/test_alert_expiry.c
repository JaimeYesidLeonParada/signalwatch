#include "unity.h"
#include "alert_expiry.h"

static alert_expiry_t e;

void setUp(void) { alert_expiry_init(&e); }
void tearDown(void) {}

static void test_nothing_expires_without_alerts(void)
{
    TEST_ASSERT_FALSE(alert_expiry_check(&e, 0, 60000));
}

static void test_alert_expires_after_10_seconds_without_hearing_it(void)
{
    alert_expiry_update(&e, 0, true, 1000);
    TEST_ASSERT_FALSE(alert_expiry_check(&e, 0, 10999));
    TEST_ASSERT_TRUE(alert_expiry_check(&e, 0, 11000));
}

// Una sirena que sigue sonando se clasifica cada ~2 s: no debe borrarse.
static void test_hearing_the_alert_again_restarts_the_countdown(void)
{
    alert_expiry_update(&e, 0, true, 0);
    alert_expiry_update(&e, 0, true, 9000);
    TEST_ASSERT_FALSE(alert_expiry_check(&e, 0, 18999));
    TEST_ASSERT_TRUE(alert_expiry_check(&e, 0, 19000));
}

static void test_expiry_is_reported_only_once(void)
{
    alert_expiry_update(&e, 0, true, 0);
    TEST_ASSERT_TRUE(alert_expiry_check(&e, 0, 10000));
    TEST_ASSERT_FALSE(alert_expiry_check(&e, 0, 10250));
}

static void test_alert_that_already_ended_does_not_expire(void)
{
    alert_expiry_update(&e, 0, true, 0);
    alert_expiry_update(&e, 0, false, 2000);
    TEST_ASSERT_FALSE(alert_expiry_check(&e, 0, 60000));
}

static void test_an_expired_alert_can_start_again(void)
{
    alert_expiry_update(&e, 0, true, 0);
    alert_expiry_check(&e, 0, 10000);
    alert_expiry_update(&e, 0, true, 20000);
    TEST_ASSERT_FALSE(alert_expiry_check(&e, 0, 29999));
    TEST_ASSERT_TRUE(alert_expiry_check(&e, 0, 30000));
}

static void test_each_alert_has_its_own_countdown(void)
{
    alert_expiry_update(&e, 0, true, 0);
    alert_expiry_update(&e, 2, true, 5000);
    TEST_ASSERT_TRUE(alert_expiry_check(&e, 0, 10000));
    TEST_ASSERT_FALSE(alert_expiry_check(&e, 2, 10000));
    TEST_ASSERT_TRUE(alert_expiry_check(&e, 2, 15000));
}

// El contador de 32 bits da la vuelta cada ~49 dias.
static void test_counter_wrap_around_does_not_expire_early(void)
{
    alert_expiry_update(&e, 0, true, 0xFFFFFFFFu - 999u);
    TEST_ASSERT_FALSE(alert_expiry_check(&e, 0, 8999));   // pasaron 9999 ms
    TEST_ASSERT_TRUE(alert_expiry_check(&e, 0, 9000));    // pasaron 10000 ms
}

static void test_slot_out_of_range_is_ignored(void)
{
    alert_expiry_update(&e, -1, true, 0);
    alert_expiry_update(&e, ALERT_EXPIRY_SLOTS, true, 0);
    TEST_ASSERT_FALSE(alert_expiry_check(&e, -1, 60000));
    TEST_ASSERT_FALSE(alert_expiry_check(&e, ALERT_EXPIRY_SLOTS, 60000));
}

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_nothing_expires_without_alerts);
    RUN_TEST(test_alert_expires_after_10_seconds_without_hearing_it);
    RUN_TEST(test_hearing_the_alert_again_restarts_the_countdown);
    RUN_TEST(test_expiry_is_reported_only_once);
    RUN_TEST(test_alert_that_already_ended_does_not_expire);
    RUN_TEST(test_an_expired_alert_can_start_again);
    RUN_TEST(test_each_alert_has_its_own_countdown);
    RUN_TEST(test_counter_wrap_around_does_not_expire_early);
    RUN_TEST(test_slot_out_of_range_is_ignored);
    return UNITY_END();
}
