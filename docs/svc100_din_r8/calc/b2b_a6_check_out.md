| pin | net | adjacent nets | diagonal nets | rule | result |
|---|---|---|---|---|---|
| 1 | CPU_PRES1_N | NC, NC | NC | all adjacent = NC | OK |
| 2 | NC | NC, CPU_PRES1_N | NC | - | OK |
| 3 | NC | CPU_PRES1_N, GSENSE, NC | NC, NC | - | OK |
| 4 | NC | NC, NC, NC | CPU_PRES1_N, GSENSE | - | OK |
| 5 | GSENSE | NC, NC, NC | NC, NC | all adjacent = NC | OK |
| 6 | NC | NC, NC, GSENSE | NC, NC | - | OK |
| 7 | NC | GSENSE, GND, NC | NC, GND | - | OK |
| 8 | NC | NC, GND, NC | GSENSE, GND | - | OK |
| 9 | GND | NC, KA_ARM, GND | NC, GND | - | OK |
| 10 | GND | NC, GND, GND | NC, KA_ARM | - | OK |
| 11 | KA_ARM | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 12 | GND | GND, GND, KA_ARM | GND, GND | - | OK |
| 13 | GND | KA_ARM, KA_KILL_N, GND | GND, GND | - | OK |
| 14 | GND | GND, GND, GND | KA_ARM, KA_KILL_N | - | OK |
| 15 | KA_KILL_N | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 16 | GND | GND, GND, KA_KILL_N | GND, GND | - | OK |
| 17 | GND | KA_KILL_N, FLT_REL, GND | GND, GND | - | OK |
| 18 | GND | GND, GND, GND | KA_KILL_N, FLT_REL | - | OK |
| 19 | FLT_REL | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 20 | GND | GND, GND, FLT_REL | GND, GND | - | OK |
| 21 | GND | FLT_REL, OUT_FAULT_N, GND | GND, GND | - | OK |
| 22 | GND | GND, GND, GND | FLT_REL, OUT_FAULT_N | - | OK |
| 23 | OUT_FAULT_N | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 24 | GND | GND, GND, OUT_FAULT_N | GND, GND | - | OK |
| 25 | GND | OUT_FAULT_N, OUT1_CMD, GND | GND, GND | - | OK |
| 26 | GND | GND, GND, GND | OUT_FAULT_N, OUT1_CMD | - | OK |
| 27 | OUT1_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 28 | GND | GND, GND, OUT1_CMD | GND, GND | - | OK |
| 29 | GND | OUT1_CMD, OUT2_CMD, GND | GND, GND | - | OK |
| 30 | GND | GND, GND, GND | OUT1_CMD, OUT2_CMD | - | OK |
| 31 | OUT2_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 32 | GND | GND, GND, OUT2_CMD | GND, GND | - | OK |
| 33 | GND | OUT2_CMD, OUT3_CMD, GND | GND, GND | - | OK |
| 34 | GND | GND, GND, GND | OUT2_CMD, OUT3_CMD | - | OK |
| 35 | OUT3_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 36 | GND | GND, GND, OUT3_CMD | GND, GND | - | OK |
| 37 | GND | OUT3_CMD, OUT4_CMD, GND | GND, GND | - | OK |
| 38 | GND | GND, GND, GND | OUT3_CMD, OUT4_CMD | - | OK |
| 39 | OUT4_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 40 | GND | GND, GND, OUT4_CMD | GND, GND | - | OK |
| 41 | GND | OUT4_CMD, OUT5_CMD, GND | GND, GND | - | OK |
| 42 | GND | GND, GND, GND | OUT4_CMD, OUT5_CMD | - | OK |
| 43 | OUT5_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 44 | GND | GND, GND, OUT5_CMD | GND, GND | - | OK |
| 45 | GND | OUT5_CMD, OUT6_CMD, GND | GND, GND | - | OK |
| 46 | GND | GND, GND, GND | OUT5_CMD, OUT6_CMD | - | OK |
| 47 | OUT6_CMD | GND, GND, GND | GND, GND | all adjacent = GND | OK |
| 48 | GND | GND, GND, OUT6_CMD | GND, GND | - | OK |
| 49 | GND | OUT6_CMD, RB_A, GND | GND, RB_B | - | OK |
| 50 | GND | GND, RB_B, GND | OUT6_CMD, RB_A | - | OK |
| 51 | RB_A | GND, FA_A, RB_B | GND, FA_B | - | OK |
| 52 | RB_B | GND, FA_B, RB_A | GND, FA_A | - | OK |
| 53 | FA_A | RB_A, FB_A, FA_B | RB_B, FB_B | - | OK |
| 54 | FA_B | RB_B, FB_B, FA_A | RB_A, FB_A | - | OK |
| 55 | FB_A | FA_A, I2C_SDA, FB_B | FA_B, I2C_SCL | - | OK |
| 56 | FB_B | FA_B, I2C_SCL, FB_A | FA_A, I2C_SDA | - | OK |
| 57 | I2C_SDA | FB_A, IOX_INT_N, I2C_SCL | FB_B, GND | - | OK |
| 58 | I2C_SCL | FB_B, GND, I2C_SDA | FB_A, IOX_INT_N | - | OK |
| 59 | IOX_INT_N | I2C_SDA, WATER1, GND | I2C_SCL, WATER2 | - | OK |
| 60 | GND | I2C_SCL, WATER2, IOX_INT_N | I2C_SDA, WATER1 | - | OK |
| 61 | WATER1 | IOX_INT_N, IR_TX, WATER2 | GND, IR_RX | - | OK |
| 62 | WATER2 | GND, IR_RX, WATER1 | IOX_INT_N, IR_TX | - | OK |
| 63 | IR_TX | WATER1, SVC_BTN, IR_RX | WATER2, V24_SENSE | - | OK |
| 64 | IR_RX | WATER2, V24_SENSE, IR_TX | WATER1, SVC_BTN | - | OK |
| 65 | SVC_BTN | IR_TX, +3V3, V24_SENSE | IR_RX, +3V3 | - | OK |
| 66 | V24_SENSE | IR_RX, +3V3, SVC_BTN | IR_TX, +3V3 | - | OK |
| 67 | +3V3 | SVC_BTN, NC, +3V3 | V24_SENSE, NC | no adjacent safety/PRES | OK |
| 68 | +3V3 | V24_SENSE, NC, +3V3 | SVC_BTN, NC | no adjacent safety/PRES | OK |
| 69 | NC | +3V3, CPU_PRES2_N, NC | +3V3, NC | - | OK |
| 70 | NC | +3V3, NC, NC | +3V3, CPU_PRES2_N | - | OK |
| 71 | CPU_PRES2_N | NC, NC | NC | all adjacent = NC | OK |
| 72 | NC | NC, CPU_PRES2_N | NC | - | OK |

Rule failures: none
Diagonal non-GND/NC neighbours of safety/PRES pins (residual, layout/assembly): none
