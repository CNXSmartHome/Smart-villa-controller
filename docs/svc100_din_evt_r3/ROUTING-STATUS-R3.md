# SVC-100 DIN EVT-R3 - main PCB routing status per circuit (KiCad DRC after Freerouting stage B, zones filled)

| Circuit | Unconnected pad reports (KiCad DRC) | Nets affected |
|---|---|---|
| AP63203 buck | 1 | BST (1) |
| Power distribution | 29 | GND (12), +3V3 (3), +5V_PSU (3), PSU_OK (3), PSU_SENSE (3), USB_EN (2), VBAT (2), ILIM (1) |
| W5500 Ethernet | 29 | +3V3A (6), XO (2), EXRES (2), TXP (2), RXN (2), RXCM (2), ETH_CS (2), ETH_RST (2), XI (1), XO_X (1), W1V2 (1), TXN (1), RXP (1), RDP (1), ETH_INT (1), ETH_MISO (1), ETH_MOSI (1) |
| USB CH340C | 15 | USB_DP (3), DTR (2), U0TXD (2), U0RXD (2), CC1 (1), CC2 (1), CH_TX (1), RTS (1), Q5B (1), Q6B (1) |
| RS485 | 8 | RS485_RX (3), RS485_TX (3), RS_EN (2) |
| Relay drivers | 29 | GATE1 (3), RLY_INH (3), GATE3 (2), GATE4 (2), RLY1_CTRL (2), RLY2_CTRL (2), RLY3_CTRL (2), RLY_ARM (2), ARM_Q (2), ARM_RC (2), COIL1 (1), COIL3 (1), COIL4 (1), GATE2 (1), RLY4_CTRL (1), ARM_B (1), ARM_CX (1) |
| DI / Pulse | 38 | DI1 (3), DI3 (3), DI3_C (3), DI4 (3), PLS_C (3), PULSE (3), DI1_A (2), DI2_C (2), DI3_A (2), DI4_C (2), DI4_A (2), PLS_A (2), PLS_N (2), DI1_S (1), DI2 (1), DI2_A (1), DI3_S (1), DI4_S (1), PLS_S (1) |
| ESP32 GPIO / misc | 15 | EN (4), IO0 (3), SDA (3), BTN_SET (3), SCL (1), LED_STAT (1) |
| other | 0 |  |

Total unconnected pad reports: 164 (KiCad counts a pad once per missing link).
