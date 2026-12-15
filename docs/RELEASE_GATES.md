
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
