/**
 * @file dinput.c
 * @brief Debounced digital input driver implementation (see dinput.h).
 *
 * Reads RAW input levels through the HAL (hal_din_read_mask) and applies the
 * active-low mask + pure debounce integrator in this layer. A periodic task
 * (~1 kHz) samples all channels. On native-GPIO targets (SVC-100) a GPIO edge
 * ISR additionally wakes the sampler promptly on the first edge; on expander
 * targets (KinCony, no per-pin IRQ) the periodic tick alone drives sampling.
 * No blocking, no allocation after start.
 */
#include "dinput.h"
#include "dinput_debounce.h"
#include "eventbus.h"
#include "hal_board.h"
#include "sdkconfig.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <inttypes.h>

#if CONFIG_SVC_TARGET_SVC100_REVA
#include "board.h"          /* board_dinput_gpio() for the native edge ISR */
#include "driver/gpio.h"
#endif

static const char *TAG = "dinput";

#define DINPUT_TICK_MS   2   /* sampling period */

static dinput_cfg_t       s_cfg;
static dinput_debounce_t  s_db[HAL_MAX_DIN];
static volatile uint32_t  s_stable_mask;
static TaskHandle_t       s_task;
static bool               s_started;

/** Logical-active from a raw-level bit + the per-channel active-low mask. */
static inline bool active_from_raw(uint8_t ch, uint32_t raw_mask)
{
    bool raw_high   = (raw_mask >> ch) & 0x1u;
    bool active_low = (s_cfg.active_low >> ch) & 0x1u;
    return active_low ? !raw_high : raw_high;
}

#if CONFIG_SVC_TARGET_SVC100_REVA
static void IRAM_ATTR dinput_isr(void *arg)
{
    (void)arg;
    BaseType_t hp = pdFALSE;
    if (s_task != NULL) {
        vTaskNotifyGiveFromISR(s_task, &hp);
    }
    if (hp == pdTRUE) {
        portYIELD_FROM_ISR();
    }
}
#endif

static void dinput_task(void *arg)
{
    (void)arg;
    const TickType_t period = pdMS_TO_TICKS(DINPUT_TICK_MS);
    uint8_t n = hal_din_count();
    for (;;) {
        /* Wake on an edge notification (native targets) or the periodic tick. */
        ulTaskNotifyTake(pdTRUE, period);

        uint32_t raw = hal_din_read_mask();      /* one batched read per tick */
        for (uint8_t ch = 0; ch < n; ++ch) {
            bool active = active_from_raw(ch, raw);
            if (dinput_debounce_update(&s_db[ch], active)) {
                bool level = s_db[ch].stable;
                if (level) {
                    s_stable_mask |= (uint32_t)(1U << ch);
                } else {
                    s_stable_mask &= (uint32_t)~(1U << ch);
                }
                svc_event_t ev = {
                    .type = EVT_DINPUT_EDGE,
                    .arg0 = ch,
                    .arg1 = level ? 1 : 0,
                };
                (void)eventbus_post(&ev, 10);
                ESP_LOGD(TAG, "ch%u edge -> %d", ch, level);
            }
        }
    }
}

svc_err_t dinput_start(const dinput_cfg_t *cfg)
{
    SVC_CHECK_ARG(cfg != NULL);
    if (s_started) {
        return SVC_OK;
    }
    s_cfg = *cfg;

    uint8_t n = hal_din_count();
    uint32_t raw = hal_din_read_mask();
    uint8_t ticks = (uint8_t)svc_clamp_i32(cfg->debounce_ms / DINPUT_TICK_MS, 1, 255);
    for (uint8_t ch = 0; ch < n; ++ch) {
        bool active = active_from_raw(ch, raw);
        dinput_debounce_init(&s_db[ch], ticks, active);
        if (active) {
            s_stable_mask |= (uint32_t)(1U << ch);
        }
    }

#if CONFIG_SVC_TARGET_SVC100_REVA
    /* Native GPIO edge ISR (SVC-100). The GPIO ISR service may already be
       installed by another driver. */
    esp_err_t isr_rc = gpio_install_isr_service(0);
    if (isr_rc != ESP_OK && isr_rc != ESP_ERR_INVALID_STATE) {
        ESP_LOGE(TAG, "isr service install failed: 0x%x", (int)isr_rc);
        return isr_rc;
    }
    uint8_t added = 0;
    for (uint8_t ch = 0; ch < n; ++ch) {
        esp_err_t rc = gpio_isr_handler_add(board_dinput_gpio(ch), dinput_isr, NULL);
        if (rc != ESP_OK) {
            ESP_LOGE(TAG, "isr add ch%u failed: 0x%x; unwinding", ch, (int)rc);
            for (uint8_t j = 0; j < added; ++j) {
                gpio_isr_handler_remove(board_dinput_gpio(j));
            }
            return rc;
        }
        added++;
    }
#endif

    if (xTaskCreatePinnedToCore(dinput_task, "dinput", 3072, NULL, 5,
                                &s_task, 1) != pdPASS) {
#if CONFIG_SVC_TARGET_SVC100_REVA
        for (uint8_t ch = 0; ch < n; ++ch) {
            gpio_isr_handler_remove(board_dinput_gpio(ch));
        }
#endif
        s_task = NULL;
        return ESP_ERR_NO_MEM;
    }
    s_started = true;
    ESP_LOGI(TAG, "started (%u ch, debounce=%" PRIu16 "ms, active_low=0x%08" PRIx32 ")",
             n, cfg->debounce_ms, cfg->active_low);
    return SVC_OK;
}

svc_err_t dinput_get(uint8_t channel, bool *out_active)
{
    SVC_CHECK_ARG(channel < hal_din_count() && out_active != NULL);
    *out_active = (s_stable_mask >> channel) & 0x1;
    return SVC_OK;
}

uint32_t dinput_state_mask(void)
{
    return s_stable_mask;
}
