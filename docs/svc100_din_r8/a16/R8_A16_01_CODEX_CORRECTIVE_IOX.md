# R8 A16-01 — CORRECTIVE handoff → Codex: TCA9555 addresses and bit maps (IR-A15-01, P0)

**From:** Claude (hardware). **To:** Codex (firmware owner). **Date:** 2026-12-23. **Priority:** P0 — use this before any I²C / MODEL_ID / safety-readback code.
**Source of truth:** native KiCad netlist `hardware/kicad/r8_claude/reports/a14/a14_svc_pwr_net.xml`, checked pin by pin against TI TCA9555 SCPS200E (PW pinout, address 0b0100 A2 A1 A0) by `gen/a16_iox_map_check.py` → `A16_IOX_MAP_CHECK.md` (every port pin and every symbol pin name match; one documentation finding).

## What was wrong
| Document | Wrong text | Correct |
|---|---|---|
| `a15/R8_A15_04_CODEX_HANDOFF_VARIANTS.md` FW-VAR-01 (A15) | U47 at 0x25, MODEL_ID0 = P07, MODEL_ID1 = P10 | **U47 at 0x21, MODEL_ID0 = P03 (pin 7), MODEL_ID1 = P04 (pin 8)**. P07 = PG_3V3, P10 = KA_CLR |
| `R8_CODEX_HANDOFF_BUS_MANAGER.md` §13 (A4) | "TCA9555 #2 @0x25" | **0x21** (bit map in §13 was right) |
| schematic value text U47 "TCA9555PWR #2 (addr 0x25)" | 0x25 | 0x21 — value-text correction proposed as **ECO-DOC-1** (no electrical change; baseline not edited this round) |
Cause: pin numbers 7/8 were mis-read as port names P07/P10 in A15, and the A4 value text carried an intended address that the A2 strap never had. No hardware change is proposed: 0x21 is free on the bus.

## Correct I²C bus (all variants)
| Device | Address | Straps (A2 A1 A0) |
|---|---|---|
| U46 TCA9555 #1 | **0x24** | +3V3, GND, GND |
| U47 TCA9555 #2 | **0x21** | GND, GND, +3V3 |
| U3 PCF85063A RTC (PCB B) | 0x51 | fixed |
(TCA6416A 0x20 from A3 no longer exists in R8.)

## Correct bit maps (all ports are inputs; no expander output is used)
| Port | U46 @0x24 | U47 @0x21 |
|---|---|---|
| P00 | KEYCARD_IN | OUT5_RB |
| P01 | DI1_IN | OUT6_RB |
| P02 | DI2_IN | RAIL_RB_X |
| P03 | DI3_IN | **MODEL_ID0** |
| P04 | DI4_IN | **MODEL_ID1** |
| P05 | SVC_BTN | CPU_PRESENT |
| P06 | IN_ANY | PWR_OK |
| P07 | RAIL_RB | PG_3V3 |
| P10 | OUT1_RB | KA_CLR |
| P11 | OUT2_RB | RB_PWR_FLT |
| P12 | OUT3_RB | RAIL_OK_A |
| P13 | OUT4_RB | RAIL_OK_B |
| P14 | KA_EN1 | unused (NC, internal pull-up → reads 1) |
| P15 | KA_EN2 | unused (NC, internal pull-up → reads 1) |
| P16 | PG_24V | GND_OK |
| P17 | SFL_OK | LATCH_OK |
INT of both = IOX_INT_N (shared, open-drain).

## Hardware facts to rely on
- TCA9555 has an **internal I/O pull-up** (TI: the only difference from TCA9535). Any open or unused input reads **1**. Firmware must not treat "1" on a safety-readback bit as proof that a signal source is present.
- Configuration register: leave all 16 bits as inputs (power-on default). Never write the configuration register to outputs on either device.
- MODEL_ID decode and its fault handling: see `R8_A16_02_MODEL_ID_FMEA.md` and FW-VAR-04 test vectors in `a16/fw_vectors/`.

## Actions for Codex
1. Replace any 0x25 constant for U47 with 0x21; add a boot check that both 0x24 and 0x21 ACK, else fault `IOX_MISSING` (no KA_ARM).
2. Re-map MODEL_ID to U47 P03/P04; re-check every use of U47 P07 (PG_3V3) and P10 (KA_CLR).
3. Re-run host tests of FW-VAR-01 with the corrected map.
