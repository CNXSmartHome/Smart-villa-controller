# SVC-100 Lite (Wi-Fi only, no RS-485) — assembly-variant proposal (for reviewer, not applied)

Same PCB A / PCB B, same stencil, same housing. Only parts are left unfitted (DNP). Baseline **not** changed; this needs an ECO (assembly variant) and reviewer disposition. Prototype-5 stays fully populated.

## DNP list (SVC-100, from the KiCad netlists A14 pwr / A13 cpu)
| Board | Refs | Function | $ @100 |
|---|---|---|---|
| cpu | U4, U5 | THVD2410DR RoomBus / Field Bus A transceivers | 1.70 |
| cpu | SW4, SW5 | termination/bias DIP switches | 0.36 |
| cpu | R14–R17, R18–R21 | termination and bias resistors (MPN still open) | — |
| pwr | U48, R135–R140 (R135 MODE, R136–R138 UVLO, R139 ILIM, R140 FLT pull-up), C60 | TPS26600 RoomBus power eFuse | 1.22 |
| pwr | C61, D27 | 24V_RB bulk + TVS | 0.10 |
| pwr | D28–D31 | bus-line TVS | 0.12 |
| pwr | F3, F4 | Field Bus A series protection (V-7, TBD) | 0.40 (est.) |
| pwr | D32, F5 | 24V_FIELD aux feed (J1 pins 3/4 become unpowered) | 0.13 |
| pwr | J5, J6 | RoomBus and Field Bus A terminals (THT, 16 joints) | 0.77 + joints 0.28 |
| | | **Total ≈ $4.8 @100 → ≈ $5.0–5.5 per unit @500** incl. hand-solder and the future V-7 network | |

## Must stay fitted (checked)
| Ref | Why |
|---|---|
| U47 TCA9555 #2 | also carries GND_OK, RAIL_OK_A/B, LATCH_OK, PWR_OK, KA_CLR, CPU_PRESENT readback (safety diagnostics) |
| R10 / R11 (RB_DE / FA_DE pull-downs) | keep DE low; harmless without transceiver, avoids re-spin of the variant table |
| R12, R13, R141, R142 | SVC-200 FB idle bias network (already variant-controlled) |
| J1 | main 24 V input terminal (pins 3/4 = AUX2 only lose their feed) |
| TP33–TP36 | test points (no part cost) |
| Everything in SFL, keep-alive, seen latches, OVP, inhibit, CPU_PRESENT/GND sense | not part of the RS-485 blocks — unaffected |

## Fail-safe / floating-pin check
| Net | Without transceiver | Action |
|---|---|---|
| RB_RX (ESP32 IO15), FA_RX (IO18) | **floating** (no external pull-up in R8) | firmware: do not start the UARTs and enable the internal pull-up on the Lite model ID (Codex) — or fit a 100 k pull-up (adds 2 parts to both variants: reviewer to choose) |
| RB_TX, FA_TX, RB_DE, FA_DE | driven by ESP32 / pulled down | none |
| RB_PWR_FLT (TCA9555 U47 P11) | R140 DNP → input floats | **keep R140 fitted** (cost 0.002) so the expander input is defined; firmware ignores it on Lite |
| RB_SHDN, RB_UVLO, RB_MODE, RB_ILIM, RB_DVDT | only U48 pins + test points | none |
| 24V_RB, 24V_FIELD | not powered | terminals absent; AUX2 pins on J1 unpowered → label / housing insert |

Correction to the DNP table above: **R140 stays fitted** (row kept for traceability).

## Variant identification
MODEL_ID0/1 (R113–R116 on PCB A) already encode the model; one free code is assigned to "SVC-100 Lite". Firmware (Codex) must read it before starting the bus UARTs.

## Open items for the reviewer
1. Accept firmware-only handling of RB_RX/FA_RX or add 100 k pull-ups.
2. Housing: blank inserts for the J5/J6 openings and a label that AUX2 on J1 is unpowered.
3. Production: separate BOM/CPL per variant; build Lite only in lots large enough to absorb the separate setup (≥ ~50).
