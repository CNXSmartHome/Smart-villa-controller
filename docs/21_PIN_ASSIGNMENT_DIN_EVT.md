# 21 — Pin assignment: SVC-100 DIN EVT (ESP32-WROOM-32UE-N4)

Source of truth: `components/hal_svc100din/include/svc100din_board.h`.
Checked against the R7F main board `hardware/kicad/rd140_claude/svc100_din_main_evt.kicad_pcb`
(sha256 9920816f…), U2 pad → net, using the Espressif ESP32-WROOM-32E/UE pin definitions
(pads 17–22 and 32 are NC on the E/UE module). Evidence:
`docs/svc100_din_evt_r7/engineering/r7_claude/r7f/R7F_RD176_U2_pinmap_check.txt` → **ALL MATCH (39 pads)**.
Host test `test_din_profile` checks: no GPIO used twice, no output on GPIO34–39, relay gates
not on strapping/flash pins.

| Function | Macro | GPIO | Pad | Board net | Electrical notes |
|---|---|---:|---:|---|---|
| Relay 1 gate | `DIN_GPIO_RELAY_0` | 23 | 37 | RLY1_CTRL | 100 Ω series, 4.7 k pull-down, active-high; also HMI LED R1 (J6-7) |
| Relay 2 gate | `DIN_GPIO_RELAY_1` | 19 | 31 | RLY2_CTRL | as above (J6-8) |
| Relay 3 gate | `DIN_GPIO_RELAY_2` | 18 | 30 | RLY3_CTRL | as above (J6-9) |
| Relay 4 gate | `DIN_GPIO_RELAY_3` | 4 | 26 | RLY4_CTRL | strap (don't-care at boot with pull-down) (J6-10) |
| Relay keep-alive | `DIN_GPIO_RLY_ARM` | 12 | 14 | RLY_ARM | **MTDI strap**: R8 10 k pull-down keeps VDD_SDIO 3.3 V; must be LOW at reset. 1 k → U16 74LVC1G123 B input |
| DI 1 | `DIN_GPIO_DIN_0` | 14 | 13 | DI1 | opto, active-low, external pull-up |
| DI 2 | `DIN_GPIO_DIN_1` | 27 | 12 | DI2 | idem |
| DI 3 | `DIN_GPIO_DIN_2` | 26 | 11 | DI3 | idem |
| DI 4 | `DIN_GPIO_DIN_3` | 25 | 10 | DI4 | idem |
| Pulse (DI 5, "PLS") | `DIN_GPIO_DIN_4` | 34 | 6 | PULSE | input-only, opto U15 |
| RS485 TX (UART2) | `DIN_GPIO_RS485_TX` | 17 | 28 | RS485_TX | THVD1406 auto-direction: no DE pin |
| RS485 RX (UART2) | `DIN_GPIO_RS485_RX` | 16 | 27 | RS485_RX | |
| SET button | `DIN_GPIO_BTN_SET` | 13 | 16 | BTN_SET | R52 10 k pull-up, active-low (HMI) |
| Status LED "NET" | `DIN_GPIO_LED_STAT` | 2 | 24 | LED_STAT | **strap** (must be LOW/float for download mode); driven LOW at init |
| PSU_OK sense | `DIN_GPIO_PSU_SENSE` | 39 | 5 | PSU_SENSE | input-only; TLV803M 4.38 V |
| I2C SDA | `DIN_GPIO_I2C_SDA` | 21 | 33 | SDA | HMI OLED pads + U5 RTC, both DNP; **not initialised (RTC disabled for EVT)** |
| I2C SCL | `DIN_GPIO_I2C_SCL` | 22 | 36 | SCL | idem |
| ETH SCLK | `DIN_GPIO_ETH_SCLK` | 32 | 8 | ETH_SCLK | via U18 74LVC125 to J9 (LAN option) |
| ETH MOSI | `DIN_GPIO_ETH_MOSI` | 33 | 9 | ETH_MOSI | |
| ETH MISO | `DIN_GPIO_ETH_MISO` | 35 | 7 | ETH_MISO | input-only |
| ETH CS | `DIN_GPIO_ETH_CS` | 5 | 29 | ETH_CS | strap; 10 k pull-up |
| ETH INT | `DIN_GPIO_ETH_INT` | 36 | 4 | ETH_INT | input-only |
| ETH RST | `DIN_GPIO_ETH_RST` | 15 | 23 | ETH_RST | **MTDO strap**; R123 4.7 k pull-down (boot log silenced — acceptable) |
| BOOT | — | 0 | 25 | IO0 | SW1 + CH340C auto-program |
| UART0 | — | 1 / 3 | 35 / 34 | U0TXD / U0RXD | CH340C console |
| EN | — | — | 3 | EN | also U16 CLR and Q7 gate (relay inhibit while in reset) |

## Comparison with the previous hardware (SVC-100 Rev A, ESP32-S3)

Rev A (`docs/20_PIN_ASSIGNMENT_REV_A.md`) is an ESP32-S3 board; no GPIO number carries over.
Function differences that the profile reflects:

| Function | Rev A | DIN EVT | Profile effect |
|---|---|---|---|
| Relays | 4, direct GPIO | 4, direct gate + **hardware keep-alive (RLY_ARM)** | new `svc100din_arm` task (two-barrier) |
| Digital inputs | 8 | 4 + pulse | `din_count = 5` |
| RS485 | 2 ports, DE via RTS | 1 port, auto-direction | `rs485_count = 1`, DE = −1 |
| RTC | DS3231 on I2C | U5 DNP | no `HAL_CAP_RTC`, I2C not initialised |
| Status LED | WS2812 | single LED on HMI | `led_set` → GPIO2 on/off |
| Buzzer | yes | none | `buzzer = NULL` |
| USB | native USB-Serial-JTAG | CH340C on UART0 | no `HAL_CAP_NATIVE_USB` |
| Ethernet | none | optional W5500 (J9) | `HAL_CAP_ETHERNET` only when `CONFIG_SVC_DIN_LAN_FITTED` |
| PSRAM / flash | 8 MB / PSRAM | 4 MB, no PSRAM | `partitions_kincony.csv` (4 MB dual OTA) |
