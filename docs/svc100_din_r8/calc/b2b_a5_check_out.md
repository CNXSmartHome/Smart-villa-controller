| pin | net | adjacent nets | diagonal nets | rule | result |
|---|---|---|---|---|---|
| 1 | CPU_PRES1_N | NC, NC | NC | all adjacent = NC | OK |
| 2 | NC | NC, CPU_PRES1_N | NC | - | OK |
| 3 | NC | CPU_PRES1_N, GND, NC | NC, GND | - | OK |
| 4 | NC | NC, GND, NC | CPU_PRES1_N, GND | - | OK |
| 5 | GND | NC, KA_ARM, GND | NC, GND | - | OK |
| 6 | GND | NC, GND, GND | NC, KA_ARM | - | OK |
| 7 | KA_ARM | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 8 | GND | GND, GND, KA_ARM | GND, GND | - | OK |
| 9 | GND | KA_ARM, KA_KILL_N, GND | GND, GND | - | OK |
| 10 | GND | GND, GND, GND | KA_ARM, KA_KILL_N | - | OK |
| 11 | KA_KILL_N | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 12 | GND | GND, GND, KA_KILL_N | GND, GND | - | OK |
| 13 | GND | KA_KILL_N, FLT_REL, GND | GND, GND | - | OK |
| 14 | GND | GND, GND, GND | KA_KILL_N, FLT_REL | - | OK |
| 15 | FLT_REL | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 16 | GND | GND, GND, FLT_REL | GND, GND | - | OK |
| 17 | GND | FLT_REL, OUT_FAULT_N, GND | GND, GND | - | OK |
| 18 | GND | GND, GND, GND | FLT_REL, OUT_FAULT_N | - | OK |
| 19 | OUT_FAULT_N | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 20 | GND | GND, GND, OUT_FAULT_N | GND, GND | - | OK |
| 21 | GND | OUT_FAULT_N, OUT1_CMD, GND | GND, GND | - | OK |
| 22 | GND | GND, GND, GND | OUT_FAULT_N, OUT1_CMD | - | OK |
| 23 | OUT1_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 24 | GND | GND, GND, OUT1_CMD | GND, GND | - | OK |
| 25 | GND | OUT1_CMD, OUT2_CMD, GND | GND, GND | - | OK |
| 26 | GND | GND, GND, GND | OUT1_CMD, OUT2_CMD | - | OK |
| 27 | OUT2_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 28 | GND | GND, GND, OUT2_CMD | GND, GND | - | OK |
| 29 | GND | OUT2_CMD, OUT3_CMD, GND | GND, GND | - | OK |
| 30 | GND | GND, GND, GND | OUT2_CMD, OUT3_CMD | - | OK |
| 31 | OUT3_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 32 | GND | GND, GND, OUT3_CMD | GND, GND | - | OK |
| 33 | GND | OUT3_CMD, OUT4_CMD, GND | GND, GND | - | OK |
| 34 | GND | GND, GND, GND | OUT3_CMD, OUT4_CMD | - | OK |
| 35 | OUT4_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 36 | GND | GND, GND, OUT4_CMD | GND, GND | - | OK |
| 37 | GND | OUT4_CMD, OUT5_CMD, GND | GND, GND | - | OK |
| 38 | GND | GND, GND, GND | OUT4_CMD, OUT5_CMD | - | OK |
| 39 | OUT5_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 40 | GND | GND, GND, OUT5_CMD | GND, GND | - | OK |
| 41 | GND | OUT5_CMD, OUT6_CMD, GND | GND, GND | - | OK |
| 42 | GND | GND, GND, GND | OUT5_CMD, OUT6_CMD | - | OK |
| 43 | OUT6_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 44 | GND | GND, GND, OUT6_CMD | GND, GND | - | OK |
| 45 | GND | OUT6_CMD, RB_A, GND | GND, RB_B | - | OK |
| 46 | GND | GND, RB_B, GND | OUT6_CMD, RB_A | - | OK |
| 47 | RB_A | GND, FA_A, RB_B | GND, FA_B | - | OK |
| 48 | RB_B | GND, FA_B, RB_A | GND, FA_A | - | OK |
| 49 | FA_A | RB_A, FB_A, FA_B | RB_B, FB_B | - | OK |
| 50 | FA_B | RB_B, FB_B, FA_A | RB_A, FB_A | - | OK |
| 51 | FB_A | FA_A, I2C_SDA, FB_B | FA_B, I2C_SCL | - | OK |
| 52 | FB_B | FA_B, I2C_SCL, FB_A | FA_A, I2C_SDA | - | OK |
| 53 | I2C_SDA | FB_A, IOX_INT_N, I2C_SCL | FB_B, GND | - | OK |
| 54 | I2C_SCL | FB_B, GND, I2C_SDA | FB_A, IOX_INT_N | - | OK |
| 55 | IOX_INT_N | I2C_SDA, WATER1, GND | I2C_SCL, WATER2 | - | OK |
| 56 | GND | I2C_SCL, WATER2, IOX_INT_N | I2C_SDA, WATER1 | - | OK |
| 57 | WATER1 | IOX_INT_N, IR_TX, WATER2 | GND, IR_RX | - | OK |
| 58 | WATER2 | GND, IR_RX, WATER1 | IOX_INT_N, IR_TX | - | OK |
| 59 | IR_TX | WATER1, SVC_BTN, IR_RX | WATER2, V24_SENSE | - | OK |
| 60 | IR_RX | WATER2, V24_SENSE, IR_TX | WATER1, SVC_BTN | - | OK |
| 61 | SVC_BTN | IR_TX, +3V3, V24_SENSE | IR_RX, +3V3 | - | OK |
| 62 | V24_SENSE | IR_RX, +3V3, SVC_BTN | IR_TX, +3V3 | - | OK |
| 63 | +3V3 | SVC_BTN, NC, +3V3 | V24_SENSE, NC | no adjacent safety/PRES | OK |
| 64 | +3V3 | V24_SENSE, NC, +3V3 | SVC_BTN, NC | no adjacent safety/PRES | OK |
| 65 | NC | +3V3, CPU_PRES2_N, NC | +3V3, NC | - | OK |
| 66 | NC | +3V3, NC, NC | +3V3, CPU_PRES2_N | - | OK |
| 67 | CPU_PRES2_N | NC, NC | NC | all adjacent = NC | OK |
| 68 | NC | NC, CPU_PRES2_N | NC | - | OK |

Rule failures: none
Diagonal non-GND/NC neighbours of safety/PRES pins (residual, layout/assembly): none
