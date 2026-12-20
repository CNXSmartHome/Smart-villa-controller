/**
 * @file svc100din_board.h
 * @brief SVC-100 DIN EVT pin map (ESP32-WROOM-32UE-N4, classic ESP32).
 *
 * Source of truth: hardware/kicad/rd140_claude schematic, fresh netlist export
 * docs/svc100_din_evt_r7/engineering/r7_claude/r7e/evidence/R7E_final_main_sch_export.net
 * (U2 pin -> net). Mirrored in docs/21_PIN_ASSIGNMENT_DIN_EVT.md. Changing a
 * hardware revision touches only this file (coding standard §5).
 *
 * Strapping pins used: IO0 (BOOT, SW1 + auto-program), IO2 (LED_STAT, HMI LED to
 * GND = low at reset), IO5 (ETH_CS, 10k pull-up = high, default), IO12 (RLY_ARM,
 * 10k pull-down R8 = low -> 3.3 V flash; MUST stay low at reset), IO15 (ETH_RST,
 * 4.7k pull-down R123 -> ROM boot log suppressed, W5500 held in reset until FW).
 * Input-only pins: IO34 (PULSE), IO35 (ETH_MISO), IO36 (ETH_INT), IO39 (PSU_SENSE).
 */
#ifndef SVC100DIN_BOARD_H
#define SVC100DIN_BOARD_H

#define DIN_RELAY_COUNT      4
#define DIN_DINPUT_COUNT     5      /* DI1..DI4 + PLS (opto U15)               */
#define DIN_RS485_COUNT      1

/* Relay drive: GPIO -> 100R -> AO3400A gate (4.7k pull-down). Active-high.
   The same nets drive the HMI R1..R4 LEDs through J6 pins 7..10. */
#define DIN_GPIO_RELAY_0     23     /* RLY1_CTRL, U2.37 */
#define DIN_GPIO_RELAY_1     19     /* RLY2_CTRL, U2.31 */
#define DIN_GPIO_RELAY_2     18     /* RLY3_CTRL, U2.30 */
#define DIN_GPIO_RELAY_3      4     /* RLY4_CTRL, U2.26 */

/* Relay coil-supply keep-alive: RLY_ARM -> R7 1k -> 74LVC1G123 B (rising edge)
   -> Q (ARM_Q) -> Q10 -> Q7 (gated by EN) -> Q8 high-side P-FET -> RLY_5V.
   Monostable R16 100k / C13 1 uF (~100 ms nominal, to be measured on bench). */
#define DIN_GPIO_RLY_ARM     12     /* U2.14, strapping: keep LOW at reset */

/* Opto-isolated inputs (LTV-817S, collector pull-up): RAW level, active-low. */
#define DIN_GPIO_DIN_0       14     /* DI1, U2.13 */
#define DIN_GPIO_DIN_1       27     /* DI2, U2.12 */
#define DIN_GPIO_DIN_2       26     /* DI3, U2.11 */
#define DIN_GPIO_DIN_3       25     /* DI4, U2.10 */
#define DIN_GPIO_DIN_4       34     /* PULSE (PLS), U2.6, input-only, ext. pull-up */

/* RS485 (THVD1406, automatic direction control: no DE pin). */
#define DIN_RS485_UART        2     /* UART_NUM_2 */
#define DIN_GPIO_RS485_TX    17     /* U2.28 */
#define DIN_GPIO_RS485_RX    16     /* U2.27 */
#define DIN_GPIO_RS485_DE    (-1)

/* HMI (J6): SET button (10k pull-up R52, active-low), NET status LED. */
#define DIN_GPIO_BTN_SET     13     /* U2.16 */
#define DIN_GPIO_LED_STAT     2     /* U2.24, strapping: low at reset */

/* Supervision: PSU_SENSE = PSU_OK (TLV803M 4.38 V on +5V_PSU) via 56k/100k. */
#define DIN_GPIO_PSU_SENSE   39     /* U2.5, input-only, ADC1_CH3 */

/* I2C to HMI OLED pads (DNP) and RTC U5 (DNP in EVT) — NOT initialised. */
#define DIN_GPIO_I2C_SDA     21
#define DIN_GPIO_I2C_SCL     22

/* Ethernet W5500 on the LAN option (J9), through the 74LVC125 buffer U18. */
#define DIN_ETH_SPI_HOST      2     /* SPI3_HOST on classic ESP32 (VSPI) */
#define DIN_GPIO_ETH_SCLK    32
#define DIN_GPIO_ETH_MOSI    33
#define DIN_GPIO_ETH_MISO    35     /* input-only */
#define DIN_GPIO_ETH_CS       5
#define DIN_GPIO_ETH_INT     36     /* input-only, 10k pull-up to LAN_3V3 */
#define DIN_GPIO_ETH_RST     15     /* active-low via buffer; pulled low at reset */

#endif /* SVC100DIN_BOARD_H */
