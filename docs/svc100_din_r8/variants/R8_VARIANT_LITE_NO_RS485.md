# SVC-100 Lite (Wi-Fi only, no RS-485) — assembly-variant proposal (for reviewer, not applied)

> **Superseded by A15 (reviewer disposition on 9662a90):** `../a15/R8_A15_01_ECO_VAR1.md` (ECO-VAR-1, DNP table, MODEL_ID, J1 pins), `../a15/variants/R8_A15_VARIANT_MANIFEST.csv`, `../a15/R8_A15_02_VARIANT_FMEA.md`, `../a15/R8_A15_05_LITE_COST.md`. Corrections applied below: R140 = FIT, J1.3 = NC / J1.4 = GND, RB_RX/FA_RX pull-ups R30/R31.

Same PCB A / PCB B, same stencil, same housing. Only parts are left unfitted (DNP). Baseline **not** changed; this needs an ECO (assembly variant) and reviewer disposition. Prototype-5 stays fully populated.

## DNP list (SVC-100, from the KiCad netlists A14 pwr / A13 cpu)
| Board | Refs | Function | $ @100 |
|---|---|---|---|
| cpu | U4, U5 | THVD2410DR RoomBus / Field Bus A transceivers | 1.70 |
| cpu | SW4, SW5 | termination/bias DIP switches | 0.36 |
| cpu | R14–R17, R18–R21 | termination and bias resistors (MPN still open) | — |
| pwr | U48, R136–R138 (UVLO), R139 (ILIM), C60 (R135 MODE option already DNP on all variants) | TPS26600 RoomBus power eFuse | 1.22 |
| pwr | C61, D27 | 24V_RB bulk + TVS | 0.10 |
| pwr | D28–D31 | bus-line TVS | 0.12 |
| pwr | F3, F4 | Field Bus A series protection (V-7, TBD) | 0.40 (est.) |
| pwr | D32, F5 | 24V_FIELD aux feed (J1.3 = NC on Lite; J1.4 stays 0V/GND) | 0.13 |
| pwr | J5, J6 | RoomBus and Field Bus A terminals (THT, 16 joints) | 0.77 + joints 0.28 |
| | | **Total ≈ $4.8 @100 → ≈ $5.0–5.5 per unit @500** incl. hand-solder and the future V-7 network | |

## Must stay fitted (checked)
| Ref | Why |
|---|---|
| U47 TCA9555 #2 | also carries GND_OK, RAIL_OK_A/B, LATCH_OK, PWR_OK, KA_CLR, CPU_PRESENT readback (safety diagnostics) |
| R10 / R11 (RB_DE / FA_DE pull-downs) | keep DE low; harmless without transceiver, avoids re-spin of the variant table |
| R12, R13, R141, R142 | SVC-200 FB idle bias network (already variant-controlled) |
| J1 | main 24 V input terminal: J1.1 24V_IN, J1.2 0V, J1.3 NC on Lite, J1.4 GND (0V) |
| **R140** | **FIT** — RB_PWR_FLT pull-up keeps the U47 input defined |
| R30, R31 (ECO-VAR-1, new) | RB_RX / FA_RX 100k idle-high pull-ups, FIT on all variants |
| TP33–TP36 | test points (no part cost) |
| Everything in SFL, keep-alive, seen latches, OVP, inhibit, CPU_PRESENT/GND sense | not part of the RS-485 blocks — unaffected |

## Fail-safe / floating-pin check
| Net | Without transceiver | Action |
|---|---|---|
| RB_RX (ESP32 IO15), FA_RX (IO18) | floating without transceiver | **reviewer decision: R30/R31 100k pull-ups (ECO-VAR-1), FIT on all variants** |
| RB_TX, FA_TX, RB_DE, FA_DE | driven by ESP32 / pulled down | none |
| RB_PWR_FLT (TCA9555 U47) | R140 FIT → input HIGH | firmware ignores it on Lite |
| RB_SHDN, RB_UVLO, RB_MODE, RB_ILIM, RB_DVDT | only U48 pins + test points | none |
| 24V_RB, 24V_FIELD | not powered | J5/J6 absent; J1.3 = NC, J1.4 = GND; openings closed by housing inserts |


## Variant identification
MODEL_ID1:0 = 10 SVC-100 / 01 SVC-200 / 00 SVC-100 Lite / 11 invalid (reviewer item 4). Lite: R113 + R116 (both pull-downs). Firmware FW-VAR-01…03.

## Open items for the reviewer
1. Accept firmware-only handling of RB_RX/FA_RX or add 100 k pull-ups.
2. Housing: blank inserts for the J5/J6 openings and a label that AUX2 on J1 is unpowered.
3. Production: separate BOM/CPL per variant; build Lite only in lots large enough to absorb the separate setup (≥ ~50).
