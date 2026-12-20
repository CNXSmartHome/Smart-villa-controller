/**
 * @file hal_svc100din.c
 * @brief SVC-100 DIN EVT HAL target — classic ESP32 (ESP32-WROOM-32UE-N4), native GPIO.
 *
 * Relays: native GPIO, active-high, de-energized = low (gate pull-downs on board).
 * Coil supply: hardware keep-alive on RLY_ARM (see svc100din_arm.h). Two barriers
 * de-energize the relays: the gate drives go low AND the keep-alive stops, so a
 * stuck gate GPIO or a hung control loop still drops the coils within ~100 ms.
 * A chip reset (EN low) clears the monostable and turns Q7 off in hardware.
 *
 * Inputs return RAW levels (active-low is applied in the dinput service).
 * RTC/I2C is not initialised (RTC DNP in EVT-1). Ethernet bring-up stays in
 * netmgr (W5500 driver still TODO there).
 *
 * STATUS: RD-176 engineering implementation — NOT bench-validated, needs Codex
 * review (relay-control change) before any hardware use.
 */
#include "hal_board.h"
#include "svc100din_board.h"
#include "svc100din_profile.h"
#include "svc100din_arm.h"
#include "driver/gpio.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <stdatomic.h>

static const char *TAG = "hal_din";

static const gpio_num_t s_relay_gpio[DIN_RELAY_COUNT] = {
    DIN_GPIO_RELAY_0, DIN_GPIO_RELAY_1, DIN_GPIO_RELAY_2, DIN_GPIO_RELAY_3 };
static const gpio_num_t s_din_gpio[DIN_DINPUT_COUNT] = {
    DIN_GPIO_DIN_0, DIN_GPIO_DIN_1, DIN_GPIO_DIN_2, DIN_GPIO_DIN_3, DIN_GPIO_DIN_4 };

static atomic_uint s_relay_shadow;            /* commanded energized bits      */
static atomic_bool s_safe_latched = true;     /* boot in safe state (disarmed) */

#define ARM_TASK_STACK  2048
#define ARM_TASK_PRIO   (configMAX_PRIORITIES - 3)
static StaticTask_t s_arm_tcb;
static StackType_t  s_arm_stack[ARM_TASK_STACK];
static TaskHandle_t s_arm_task;

static void arm_task(void *arg)
{
    (void)arg;
    TickType_t last = xTaskGetTickCount();
    int level = 0;
    for (;;) {
        bool kick = svc100din_arm_should_kick(
            atomic_load(&s_safe_latched), (uint32_t)atomic_load(&s_relay_shadow),
            hal_board_control_heartbeat_age_ms(svc_now_ms()));
        if (kick) {
            level ^= 1;                       /* rising edge every 2 periods */
        } else {
            level = 0;                        /* hold LOW: monostable times out */
        }
        (void)gpio_set_level(DIN_GPIO_RLY_ARM, level);
        vTaskDelayUntil(&last, pdMS_TO_TICKS(SVC100DIN_ARM_TOGGLE_MS));
    }
}

static svc_err_t s_init(void)
{
    /* 1. Outputs that must start de-energized: drive LOW before enabling output. */
    uint64_t out_mask = 0;
    for (int i = 0; i < DIN_RELAY_COUNT; ++i) {
        SVC_RETURN_ON_ERR(gpio_set_level(s_relay_gpio[i], 0));
        out_mask |= (1ULL << s_relay_gpio[i]);
    }
    SVC_RETURN_ON_ERR(gpio_set_level(DIN_GPIO_RLY_ARM, 0));
    SVC_RETURN_ON_ERR(gpio_set_level(DIN_GPIO_LED_STAT, 0));
    out_mask |= (1ULL << DIN_GPIO_RLY_ARM) | (1ULL << DIN_GPIO_LED_STAT);
    const gpio_config_t oc = {
        .pin_bit_mask = out_mask, .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE, .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    SVC_RETURN_ON_ERR(gpio_config(&oc));
    for (int i = 0; i < DIN_RELAY_COUNT; ++i) {
        SVC_RETURN_ON_ERR(gpio_set_level(s_relay_gpio[i], 0));
    }
    SVC_RETURN_ON_ERR(gpio_set_level(DIN_GPIO_RLY_ARM, 0));

    /* 2. Inputs: opto collectors and the SET button have external pull-ups;
          IO34/IO39 are input-only without internal pulls. */
    uint64_t in_mask = (1ULL << DIN_GPIO_BTN_SET) | (1ULL << DIN_GPIO_PSU_SENSE);
    for (int i = 0; i < DIN_DINPUT_COUNT; ++i) {
        in_mask |= (1ULL << s_din_gpio[i]);
    }
    const gpio_config_t ic = {
        .pin_bit_mask = in_mask, .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE, .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    SVC_RETURN_ON_ERR(gpio_config(&ic));

    atomic_store(&s_relay_shadow, 0u);
    atomic_store(&s_safe_latched, true);

    /* 3. Keep-alive task (static allocation, created once). */
    if (s_arm_task == NULL) {
        s_arm_task = xTaskCreateStatic(arm_task, "rly_arm", ARM_TASK_STACK, NULL,
                                       ARM_TASK_PRIO, s_arm_stack, &s_arm_tcb);
        if (s_arm_task == NULL) {
            return ESP_ERR_NO_MEM;
        }
    }
    ESP_LOGI(TAG, "%s: relays de-energized, keep-alive disarmed, PSU_SENSE=%d",
             SVC100DIN_EVT_PROFILE.board_name, gpio_get_level(DIN_GPIO_PSU_SENSE));
    return SVC_OK;
}

static svc_err_t s_relay_write(uint8_t idx, bool on)
{
    if (idx >= DIN_RELAY_COUNT) {
        return SVC_ERR_OUT_OF_RANGE;
    }
    if (on) {
        /* An explicit ON command is the only thing that clears the safe latch. */
        atomic_fetch_or(&s_relay_shadow, (1u << idx));
        atomic_store(&s_safe_latched, false);
    } else {
        atomic_fetch_and(&s_relay_shadow, ~(1u << idx));
    }
    svc_err_t rc = gpio_set_level(s_relay_gpio[idx], on ? 1 : 0);
    if (rc != SVC_OK && on) {
        atomic_fetch_and(&s_relay_shadow, ~(1u << idx));   /* do not arm on error */
    }
    return rc;
}

static svc_err_t s_relay_write_mask(uint32_t mask)
{
    svc_err_t rc = SVC_OK;
    for (uint8_t i = 0; i < DIN_RELAY_COUNT; ++i) {
        svc_err_t one = s_relay_write(i, (mask >> i) & 1u);
        if (one != SVC_OK) {
            rc = one;
        }
    }
    return rc;
}

static svc_err_t s_relay_read(uint8_t idx, bool *on)
{
    if (idx >= DIN_RELAY_COUNT) {
        return SVC_ERR_OUT_OF_RANGE;
    }
    *on = ((uint32_t)atomic_load(&s_relay_shadow) >> idx) & 1u;
    return SVC_OK;
}

static uint32_t s_din_read_mask(void)
{
    uint32_t m = 0;
    for (uint8_t i = 0; i < DIN_DINPUT_COUNT; ++i) {
        if (gpio_get_level(s_din_gpio[i])) {
            m |= (1u << i);                   /* RAW level */
        }
    }
    return m;
}

static svc_err_t s_apply_safe_state(void)
{
    /* Disarm first (keep-alive stops at its next period, <= 15 ms), then drop the
       gates; force RLY_ARM low here too so no further edge can be produced. */
    atomic_store(&s_safe_latched, true);
    atomic_store(&s_relay_shadow, 0u);
    svc_err_t rc = gpio_set_level(DIN_GPIO_RLY_ARM, 0);
    for (uint8_t i = 0; i < DIN_RELAY_COUNT; ++i) {
        svc_err_t one = gpio_set_level(s_relay_gpio[i], 0);
        if (one != SVC_OK) {
            rc = one;
        }
    }
    return rc;
}

static svc_err_t s_rs485_get_config(uint8_t port, hal_rs485_config_t *out)
{
    if (port != 0) {
        return SVC_ERR_OUT_OF_RANGE;
    }
    out->uart_port = DIN_RS485_UART;
    out->tx_gpio = DIN_GPIO_RS485_TX;
    out->rx_gpio = DIN_GPIO_RS485_RX;
    out->de_gpio = DIN_GPIO_RS485_DE;        /* -1: THVD1406 auto-direction */
    out->default_baud = 9600;
    return SVC_OK;
}

static svc_err_t s_led_set(uint8_t idx, uint8_t r, uint8_t g, uint8_t b)
{
    (void)idx;                               /* single mono NET LED on the HMI */
    return gpio_set_level(DIN_GPIO_LED_STAT, (r | g | b) ? 1 : 0);
}

static uint32_t s_button_read_mask(void)
{
    /* bit0 = SET (config) button, active-low. No reset button on this board. */
    return (gpio_get_level(DIN_GPIO_BTN_SET) == 0) ? 0x1u : 0x0u;
}

static const hal_driver_t s_din_driver = {
    .init = s_init,
    .relay_write = s_relay_write,
    .relay_write_mask = s_relay_write_mask,
    .relay_read = s_relay_read,
    .din_read = NULL,
    .din_read_mask = s_din_read_mask,
    .apply_safe_state = s_apply_safe_state,
    .rs485_get_config = s_rs485_get_config,
    .led_set = s_led_set,
    .buzzer_set = NULL,                      /* no buzzer on this board */
    .button_read_mask = s_button_read_mask,
};

svc_err_t hal_install(void)
{
    atomic_store(&s_relay_shadow, 0u);
    atomic_store(&s_safe_latched, true);
    return hal_board_register(&s_din_driver, &SVC100DIN_EVT_PROFILE);
}
