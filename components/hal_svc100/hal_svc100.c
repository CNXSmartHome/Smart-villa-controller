/**
 * @file hal_svc100.c
 * @brief SVC-100 Rev A HAL target — native ESP32-S3 GPIO (wrapper).
 *
 * Wraps the EXISTING board pin map behind hal_driver_t. No SVC-100 behavior
 * change: relays are native GPIO (active-high), de-energized = low. The dinput
 * active-low handling stays in the dinput service; the HAL returns RAW levels.
 *
 * STATUS: skeleton wrapper — compiles against ESP-IDF, retains today's behavior.
 */
#include "hal_board.h"
#include "svc100_profile.h"
#include "board.h"
#include "driver/gpio.h"
#include "driver/ledc.h"
#include "led_strip.h"
#include <string.h>

static const char *TAG = "hal_svc100";

static uint8_t s_relay_shadow;   /* energized bits, 4 relays */

/* HMI hardware owned by the HAL (SVC-024): RGB status LED (RMT led_strip) +
   buzzer (LEDC) + config/reset buttons (native GPIO, active-low, pull-up). The
   indicator/button SERVICES keep animation/debounce policy and call the
   hal_led_set/hal_buzzer_set/hal_button_read_mask primitives below. */
#define BUZZER_LEDC_TIMER  LEDC_TIMER_0
#define BUZZER_LEDC_CH     LEDC_CHANNEL_0
#define BUZZER_LEDC_MODE   LEDC_LOW_SPEED_MODE

static led_strip_handle_t s_led;

static svc_err_t hmi_init(void)
{
    const led_strip_config_t sc = {
        .strip_gpio_num = BOARD_GPIO_LED_STRIP,
        .max_leds = 1,
        .led_pixel_format = LED_PIXEL_FORMAT_GRB,
    };
    const led_strip_rmt_config_t rc = {
        .clk_src = RMT_CLK_SRC_DEFAULT,
        .resolution_hz = 10 * 1000 * 1000,
    };
    SVC_RETURN_ON_ERR(led_strip_new_rmt_device(&sc, &rc, &s_led));
    SVC_RETURN_ON_ERR(led_strip_clear(s_led));

    const ledc_timer_config_t tc = {
        .speed_mode = BUZZER_LEDC_MODE, .timer_num = BUZZER_LEDC_TIMER,
        .duty_resolution = LEDC_TIMER_10_BIT, .freq_hz = 2000, .clk_cfg = LEDC_AUTO_CLK,
    };
    SVC_RETURN_ON_ERR(ledc_timer_config(&tc));
    const ledc_channel_config_t cc = {
        .gpio_num = BOARD_GPIO_BUZZER, .speed_mode = BUZZER_LEDC_MODE,
        .channel = BUZZER_LEDC_CH, .timer_sel = BUZZER_LEDC_TIMER, .duty = 0, .hpoint = 0,
    };
    SVC_RETURN_ON_ERR(ledc_channel_config(&cc));

    const gpio_config_t gc = {
        .pin_bit_mask = (1ULL << BOARD_GPIO_BTN_CONFIG) | (1ULL << BOARD_GPIO_BTN_RESET),
        .mode = GPIO_MODE_INPUT, .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE, .intr_type = GPIO_INTR_DISABLE,
    };
    return gpio_config(&gc);
}

static svc_err_t s_init(void)
{
    SVC_RETURN_ON_ERR(board_init());   /* relays low, inputs pull-up, I2C */
    return hmi_init();                 /* LED + buzzer + button GPIO */
}

static svc_err_t s_led_set(uint8_t idx, uint8_t r, uint8_t g, uint8_t b)
{
    (void)idx;                         /* single status LED */
    if (s_led == NULL) {
        return ESP_ERR_INVALID_STATE;
    }
    SVC_RETURN_ON_ERR(led_strip_set_pixel(s_led, 0, r, g, b));
    return led_strip_refresh(s_led);
}

static svc_err_t s_buzzer_set(bool on, uint16_t freq_hz)
{
    if (on) {
        SVC_RETURN_ON_ERR(ledc_set_freq(BUZZER_LEDC_MODE, BUZZER_LEDC_TIMER,
                                        freq_hz ? freq_hz : 2000));
        SVC_RETURN_ON_ERR(ledc_set_duty(BUZZER_LEDC_MODE, BUZZER_LEDC_CH, 512));
    } else {
        SVC_RETURN_ON_ERR(ledc_set_duty(BUZZER_LEDC_MODE, BUZZER_LEDC_CH, 0));
    }
    return ledc_update_duty(BUZZER_LEDC_MODE, BUZZER_LEDC_CH);
}

static uint32_t s_button_read_mask(void)
{
    uint32_t m = 0;                    /* active-low: pressed == level 0 */
    if (gpio_get_level(BOARD_GPIO_BTN_CONFIG) == 0) m |= (1u << 0); /* config */
    if (gpio_get_level(BOARD_GPIO_BTN_RESET)  == 0) m |= (1u << 1); /* reset  */
    return m;
}

static svc_err_t s_relay_write(uint8_t idx, bool on)
{
    if (idx >= BOARD_RELAY_COUNT) return SVC_ERR_OUT_OF_RANGE;
    /* active-high: logical ON -> level 1. */
    SVC_RETURN_ON_ERR(gpio_set_level(board_relay_gpio(idx), on ? 1 : 0));
    if (on) s_relay_shadow |= (1u << idx); else s_relay_shadow &= ~(1u << idx);
    return SVC_OK;
}

static svc_err_t s_relay_write_mask(uint32_t mask)
{
    svc_err_t rc = SVC_OK;
    for (uint8_t i = 0; i < BOARD_RELAY_COUNT; ++i) {
        svc_err_t one = s_relay_write(i, (mask >> i) & 1u);
        if (one != SVC_OK) rc = one;
    }
    return rc;
}

static svc_err_t s_relay_read(uint8_t idx, bool *on)
{
    if (idx >= BOARD_RELAY_COUNT) return SVC_ERR_OUT_OF_RANGE;
    *on = (s_relay_shadow >> idx) & 1u;
    return SVC_OK;
}

static uint32_t s_din_read_mask(void)
{
    uint32_t m = 0;
    for (uint8_t i = 0; i < BOARD_DINPUT_COUNT; ++i) {
        if (gpio_get_level(board_dinput_gpio(i))) m |= (1u << i);  /* raw level */
    }
    return m;
}

static svc_err_t s_apply_safe_state(void)
{
    svc_err_t rc = SVC_OK;
    for (uint8_t i = 0; i < BOARD_RELAY_COUNT; ++i) {
        svc_err_t one = gpio_set_level(board_relay_gpio(i), 0);  /* de-energized */
        if (one != SVC_OK) rc = one;
    }
    s_relay_shadow = 0;
    return rc;
}

static svc_err_t s_rs485_get_config(uint8_t port, hal_rs485_config_t *out)
{
    if (port == 0) {
        out->uart_port = BOARD_RS485A_UART; out->tx_gpio = BOARD_GPIO_RS485A_TX;
        out->rx_gpio = BOARD_GPIO_RS485A_RX; out->de_gpio = BOARD_GPIO_RS485A_DE;
    } else if (port == 1) {
        out->uart_port = BOARD_RS485B_UART; out->tx_gpio = BOARD_GPIO_RS485B_TX;
        out->rx_gpio = BOARD_GPIO_RS485B_RX; out->de_gpio = BOARD_GPIO_RS485B_DE;
    } else {
        return SVC_ERR_OUT_OF_RANGE;
    }
    out->default_baud = 9600;
    return SVC_OK;
}

static const hal_driver_t s_svc100_driver = {
    .init = s_init,
    .relay_write = s_relay_write,
    .relay_write_mask = s_relay_write_mask,
    .relay_read = s_relay_read,
    .din_read = NULL,
    .din_read_mask = s_din_read_mask,
    .apply_safe_state = s_apply_safe_state,
    .rs485_get_config = s_rs485_get_config,
    .led_set = s_led_set,
    .buzzer_set = s_buzzer_set,
    .button_read_mask = s_button_read_mask,
};

svc_err_t hal_install(void)
{
    (void)TAG;
    s_relay_shadow = 0;
    return hal_board_register(&s_svc100_driver, &SVC100_REVA_PROFILE);
}
