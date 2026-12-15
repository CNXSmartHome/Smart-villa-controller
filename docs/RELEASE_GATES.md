
## RG-K1 — KinCony PCF8574 relay safe-state (MVP) — OPEN

`hal_kincony` assumes the KC868 relay modules are ACTIVE-LOW (PCF8574 output 0
energizes; idle/safe byte = 0xFF) and assumes the expander I2C addresses
(relay 0x24[/0x25], input 0x21/0x22) and RS485 pins. **Verify on a physical
KinCony board before trusting any relay:** confirm the PCF8574 power-on / reset
default output state maps to relays DE-ENERGIZED, confirm polarity and addresses.
An I2C fault must (and does in code) return a fail-safe error so the control loop
applies the safe state. Do not connect 220 V loads until RG-K1 is closed.

## SVC-100 DIN R1.3 — four separate approvals (2026-12-15)

Review of R1.2: architecture GO, schematic GO after corrections, final PCB routing NO-GO, mains NO-GO.
One gate does not imply another. ERC, netlist assertions, calculations and simulations cannot close RG-D-MAINS. Documents: `docs/svc100_din_r1_3/` (R1.1 and R1.2 sets kept for comparison).

| Gate | Status | Remaining blockers | Unlocks | Reviewer / date |
|---|---|---|---|---|
| RG-D-SCH Schematic approval | **OPEN** | reviewer accepts R1.3-CHANGES-vs-REVIEW; approves R123 pull-down (GPIO15 strap); second source for U16 and BAT54WS; pinout level C (15 parts); IP-2 resistor derating; SD-1, SD-5, SD-6, SD-9 decisions | start placement | - |
| RG-D-LAY Layout approval | **OPEN (NO-GO)** | RG-D-SCH; OPEN-FP land patterns; J1 annular ring confirmed by the PCB maker; DRC with `pcb_rules_proposed.kicad_dru`; clearance/creepage audit on real copper; enclosure re-check with the PCB STEP (L1, U16 included) | order prototype PCBs | - |
| RG-D-EVT Low-voltage EVT | **OPEN** | EVT-01 to EVT-09 recorded (T); firmware heartbeat and USB diagnostic mode; no 230 V | firmware work on low-voltage boards | - |
| RG-D-MAINS Mains safety approval | **OPEN (no 230 V)** | RG-D-LAY and RG-D-EVT; SD-1 to SD-9 including SD-2 product standard; EVT-10 to EVT-14; signed by a qualified expert or lab | 230 V and site installation | - |

EVT-10 to EVT-14 only in a lab approved in writing by the safety reviewer.

## SVC-100 DIN R1.3a — reviewer status RD-07 (2026-12-15)

Branch `hardware/svc100-din-r1.3a`, no release tag. Details: `docs/svc100_din_r1_3a/REVIEWER-DECISIONS.md`.

| Item | Status | Open items |
|---|---|---|
| Architecture | GO | - |
| Preliminary placement | GO | U16 TSSOP-8 3x3 and D61-D65 SOD-323F are slightly larger than R1.3 parts |
| Git review baseline | GO | commit 3ad9f6b |
| Schematic freeze (RG-D-SCH) | CONDITIONAL | accept U16 footprint strategy (DP vs VSSOP common); accept RD-05 resistor change (330R / 4.7k); pinout level C (U5, U11-U14, J5, Q8, Q5, Q6, U15) |
| Final PCB routing (RG-D-LAY) | NO-GO | RG-D-SCH; land patterns; DRC with proposed rules |
| Production | NO-GO | all gates, EVT, sourcing of U16 / D61-D65 |
| 230 VAC (RG-D-MAINS) | NO-GO | SD-1 corrected coordination evidence + lab test, SD-2, SD-6 (coil VA, inrush, temperature EVT-15) |

## SVC-100 DIN R1.3b — reviewer status (2026-12-15)

Branch `hardware/svc100-din-r1.3b`, no release tag. Details: `docs/svc100_din_r1_3b/REVIEWER-DECISIONS.md`.

| Item | Status | Open items |
|---|---|---|
| Architecture | GO | - |
| Preliminary placement | GO | U11-U15 footprint now SMDIP-4_W9.53mm (wider) |
| Schematic freeze (RG-D-SCH) | CONDITIONAL | RD-09 pull-up decision (47k vs 100k/47 nF); acceptance of RD-08 (DP retained); EVT-06/06c/06d results |
| Final PCB routing (RG-D-LAY) | NO-GO | RG-D-SCH; DRC with proposed rules |
| Production | NO-GO | all gates; vendor data (VENDOR-DATA-REQUESTS.md) |
| 230 VAC (RG-D-MAINS) | NO-GO | SD-1 (FR10GG50V2 coordination evidence, coil inrush), SD-2, SD-6 (CHINT data or lab EVT-14), EVT-10..15 in an approved laboratory |
