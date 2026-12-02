/*
 * raven-lab hil-smoke: the first HIL test firmware.
 *
 * Prints "raven-lab hil-smoke board=<board target> tick=<n>" once a second and blinks led0.
 * hil/tests/test_smoke.py checks that the banner appears, names the right board and keeps counting.
 *
 * SPDX-License-Identifier: MIT
 */
#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/sys/printk.h>

#define LED0_NODE DT_ALIAS(led0)

#if DT_NODE_HAS_STATUS_OKAY(LED0_NODE)
static const struct gpio_dt_spec led = GPIO_DT_SPEC_GET(LED0_NODE, gpios);
#define HAVE_LED 1
#else
#define HAVE_LED 0
#endif

int main(void)
{
	bool led_ok = false;

#if HAVE_LED
	led_ok = gpio_is_ready_dt(&led) && gpio_pin_configure_dt(&led, GPIO_OUTPUT_INACTIVE) == 0;
#endif

	for (uint32_t tick = 0;; tick++) {
		printk("raven-lab hil-smoke board=%s tick=%u\n", CONFIG_BOARD_TARGET, tick);
#if HAVE_LED
		if (led_ok) {
			gpio_pin_toggle_dt(&led);
		}
#endif
		k_msleep(1000);
	}

	return 0;
}
