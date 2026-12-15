# EVT-R5 - RD-49 LAN power sequencing and backfeed evaluation (supersedes R4b section 2)

Classes: D datasheet, G netlist, C calculation, A assumption, M hardware measurement required.
Status per RD-49: backfeed protection is NOT claimed complete; all items below end in M.

## 1. PSU_SENSE corrected (R5 10k included) - psu_sense_calc.py, PSU-SENSE-CALC-R5.txt

R4b error: the steady state ignored R5. Correct: V = +5V_PSU x R13 / (R5 + R12 + R13) = 5 x 100k / 166k = **3.012 V** (matches reviewer).

| Case (1 % resistors, IRM-10-5 +/-2.5 %, ESP32 VIH = 0.75 VDD) | PSU_SENSE | Requirement | Result |
|---|---|---|---|
| Nominal 5.000 V | 3.012 V | - | - |
| PSU low 4.875 V, worst resistors | 2.913 V | GPIO39 VIH 2.475 V (VDD 3.3) | PASS, +0.44 V |
| same, VDD 3.6 V | 2.913 V | VIH 2.700 V | PASS, +0.21 V (C) |
| PSU high 5.125 V, worst resistors | 3.112 V | U17 ON abs max 5.5 V; GPIO39 <= VDD + 0.3 | PASS |
| U17 ON, worst low | 2.913 V | VIH 1.0 V | PASS, +1.91 V |
| Brown-out edge (+5V_PSU 4.48 V, PSU_OK still high) | 2.678 V | VIH 2.70 V at VDD 3.6 | NOT GUARANTEED: GPIO39 may read 0 before the supervisor trips; U17 stays on (ON >> 1 V) |

Firmware recommendation (no hardware change): read GPIO39 as ADC1 (it is an ADC1 input) with a 2.0 V threshold instead of the digital VIH; treat LAN as down when the reading is < 2.0 V.

## 2. Timing (C)

| Event | Value |
|---|---|
| TLV803M release delay | 200 ms typ (D) |
| PSU_SENSE rise tau ((R5+R12)//R13 x C15) | 3.98 ms; U17 ON > 1.0 V at 1.60 ms; GPIO39 > 2.475 V at 6.86 ms |
| LAN_3V3 rise, CT 1 nF | 1.68 ms (10-90 %, D) |
| PSU_SENSE fall tau (R12//R13 x C15) | 3.59 ms; U17 ON < 1.0 V at 3.96 ms, < 0.5 V at 6.45 ms; GPIO39 < 0.825 V at 4.65 ms |
| +5V_PSU 4.38 V -> 3.6 V on C1 470 uF only | 1.83 ms at 0.2 A, 0.73 ms at 0.5 A (A: PSU output stage and other caps ignored) |

Consequence: on mains loss the PSU holds ~30 ms (IRM-10 hold-up, D); after the supervisor trips, +3V3 may collapse **before** U17 is switched off by its ON pin. LAN_3V3 then falls together with +3V3 through the switch. Firmware will usually not see GPIO39 fall before +3V3 is lost. M: scope +5V_PSU, PSU_OK, PSU_SENSE, +3V3, LAN_3V3 at mains removal, full and light load.

## 3. RD-49 evaluation items

| Item | Analysis | Class | Open action |
|---|---|---|---|
| Partial supply ramp | During +3V3 ramp U18 VCC = LAN_3V3 follows +3V3 through U17 (when enabled). Outputs follow inputs once VCC > ~1.65 V; R126/R127 define LAN_CS high / LAN_RST low before that. ESP32 holds GPIO15 low via R123 through boot. | G/C | M: capture LAN_CS, LAN_RST, LAN_3V3 at power-up |
| Direct MISO/INT during ESP32 power-down | GPIO35/36 are input-only. If +3V3 falls faster than LAN_3V3 (CL ~11 uF + module vs CIN ~68 uF + ESP32 load), the U17 body diode clamps LAN_3V3 <= +3V3 + ~0.7 V, so a module output high can sit up to ~0.7 V above ESP32 VDD (abs max VDD + 0.3 V). Injection current is limited only by the W5500 output. | C/A | M. Option for reviewer (not implemented, no new feature): 220 ohm series R on ETH_MISO and ETH_INT at the ESP32 |
| TPS22918 reverse current | No reverse blocking (D). Reverse path only when LAN_3V3 > +3V3; it flows into the larger +3V3 rail. | D/C | M |
| Module fault current / budget | TPS22918 has no current limit; a module short loads +3V3 directly (AP63203 limit) and browns out the ESP32 (no damage path identified). Budget: WIZ850io 141 mA typ (D), USR-ES1 needs >= 200 mA (D); 300 mA LAN allocation holds. | D/C | M: measure +3V3 droop with the module at 100 % traffic |
| SPI signal integrity | 33 ohm source R on SCLK/MOSI, GND between all ribbon signals, ribbon <= 100 mm (RD-50). Start at 8 MHz; characterise before 20 MHz. 74LVC125A tpd <= 4.8 ns (D). | D/C | M: eye/timing at 8, 16, 20 MHz |

Netlist status (G): U17, U18, R121, R123-R127, J9 as approved; independent reviewer XML inspection agrees.
