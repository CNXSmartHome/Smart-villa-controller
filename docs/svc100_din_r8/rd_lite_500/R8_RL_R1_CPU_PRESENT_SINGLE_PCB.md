# RD-LITE-500 RL-R1 — CPU_PRESENT on a single PCB (study, for focused review)

**Status:** study only. Baseline (two-board R8), Prototype-5 (Standard), schematic and firmware unchanged. No hardware revision. Applies only to the RD-LITE-500 scenarios S1/S2 (single PCB).
**Constraint:** no reduction of CPU_PRESENT protection, ground contacts or guarding (CNX-RSC-001 §4, A9 decisions).

## 1. What CPU_PRESENT does today (A14 native netlist)
| Element | Netlist | Function |
|---|---|---|
| CPU_PRES1_N, CPU_PRES2_N | B2B J8/J2 pins 1 and 71 (opposite ends); PCB B ties each to its GND with 0 Ω (cpu R28/R29); PCB A pull-ups 100 k (pwr R27/R28) | LOW only when PCB B is present, both ends mated and PCB B GND is connected |
| PRES_OK | U10 74LVC1G02 NOR(PRES1_N, PRES2_N) | HIGH only if both PRES lines are LOW |
| GSENSE → GND_OK | J8.5 Kelvin tap of PCB B GND (cpu R27 0 Ω) → R30 1 k / C14 1 nF → U8 TPS3700 OUTB; R29 1 M pull-up when PCB B is absent | GND_OK LOW when the PCB B ground is > 0.404 V away from PCB A ground |
| CPU_PRESENT | U9 74LVC1G08 = PRES_OK AND GND_OK | into U11 74LVC1G11 PWR_OK = PG_3V3 · PG_24V · CPU_PRESENT, and read on U47 P05 |
| Effect of CPU_PRESENT = 0 | PWR_OK LOW → KA_CLR → keep-alive monostables cleared → rail switches OFF → outputs OFF (hardware, independent of firmware) | |
| Safety-line defaults | OUTx_CMD, KA_ARM, KA_KILL_N, FLT_REL 100 k pull-downs on PCB A | outputs OFF when the CPU side does not drive |

Hazards covered (A4 FMEA §2): H1 PCB B absent; H2 partial mating; H3 PRES pin short to a neighbour; H4 ground loss/offset between the boards (A5 hardening, GND_OK); H5 +3V3 pins open (CPU unpowered → defaults).

## 2. What changes on a single PCB
| Hazard | Two boards (today) | Single PCB | Still needs a detector? |
|---|---|---|---|
| H1 CPU section absent | connector unplugged | not possible (same board) | no — replaced by assembly inspection (AOI/ICT) |
| H2 partial mating | tilted header | not possible | no |
| H3 PRES pin short | adjacent B2B pins | no connector pins; PRES traces become internal | the detector stays, so a trace short to GND/3V3 must still fail safe (§4 SP-03/04) |
| H4 ground offset CPU ↔ power section | 10 B2B GND contacts | GND plane + via stitching between the two sections; failure modes: cracked board, open via field, poor solder of the ESP32 module GND/EP | **yes** — keep GND_OK, sensing the CPU-section ground (module GND) against the power-section ground |
| H5 CPU unpowered | B2B +3V3 pins open | +3V3 trace/LDO open | covered as today by the pull-down defaults + PG_3V3 |
| New H6: ESP32 module lifted / not soldered | — | module solder open (one side, or all) | covered by the defaults for the GPIOs; ground side covered by H4 if GSENSE is taken from the module ground |

## 3. Options
| Option | Description | Protection vs today | Cost vs today |
|---|---|---|---|
| **P1 (recommended)** | Keep U10, U9, U8 (TPS3700 channel B), R27/R28/R29/R30/C14 and the PWR_OK gate unchanged. PRES1_N and PRES2_N become two separate traces to **two GND vias at opposite corners of the CPU section** (≥ 60 mm apart, each via inside the ESP32 module ground area). GSENSE becomes a **Kelvin trace from the ESP32 module GND/EP area** to U8, routed with no return current on it. | H1/H2 no longer possible; H3/H4/H5/H6 detected as today; firmware unchanged (CPU_PRESENT, GND_OK bits keep their meaning) | B2B pair and stack removed (RD-LITE-500 lever, already counted); CPU_PRESENT parts unchanged → **no further saving claimed** |
| P2 | As P1, but PRES lines tied through **isolated module GND pads** so they read LOW only when the module is soldered (module-presence detection) | adds H6 detection on the logic side | needs Espressif confirmation that two GND pads may be left unconnected to the board plane (RF, thermal, EP) — **OPEN**, not recommended without that |
| P3 | Remove PRES/GSENSE logic on a single PCB | removes H4/H6 detection → **reduction** | **Rejected** (constraint) |

## 4. Single-PCB FMEA (option P1)
| ID | Fault | Effect | Safe? | Detection |
|---|---|---|---|---|
| SP-01 | PRES1_N trace open | R27 pulls HIGH → PRES_OK LOW → CPU_PRESENT 0 → outputs OFF | yes | immediate (boot check FW-A6-3 / no arm) |
| SP-02 | PRES via to GND open (cracked area at one corner) | same as SP-01 | yes | immediate |
| SP-03 | PRES1_N shorted to GND elsewhere | PRES reads LOW regardless → loss of that corner's detection (latent); the other corner + GND_OK still active | latent, no unsafe output | ICT: measure PRES to GND resistance with the corner via isolated during test is not possible → **layout rule**: PRES traces on an inner layer between two GND planes, no other GND contact except the corner via; accepted residual like today's B2B-03 |
| SP-04 | PRES1_N shorted to +3V3 | PRES HIGH → CPU_PRESENT 0 → outputs OFF | yes | immediate |
| SP-05 | GSENSE trace open | R29 1 M pulls GSENSE high → U8 sees offset → GND_OK 0 → outputs OFF | yes | immediate |
| SP-06 | CPU-section ground offset > 0.404 V (plane crack, via field open, module EP open) | GND_OK 0 → outputs OFF | yes | immediate |
| SP-07 | ESP32 module not driving (reset, brownout, lifted signal pads) | pull-down defaults → KA_ARM absent → monostables expire → outputs OFF | yes | as today |
| SP-08 | U9/U10 output stuck HIGH | CPU_PRESENT path no longer inhibits (latent); PG_3V3 / PG_24V / keep-alive still independent | latent | as today S-05 (FW plausibility) — unchanged |
No new unsafe single fault compared with the two-board design; H1/H2 disappear.

## 5. Layout rules (for the S2 layout package, if the reviewer accepts P1)
1. PRES1_N / PRES2_N: one corner via each at opposite ends of the CPU section, inside the module ground area; no other connection to GND; inner layer between ground planes.
2. GSENSE: Kelvin trace from the module GND/EP via field to R30/U8, no load current, guarded by ground on both sides.
3. CPU and power sections share one ground plane with stitching vias; no plane split between them (the GND_OK detector is for faults, not for a designed offset).
4. ICT/AOI: module solder inspection (X-ray or AOI for the EP), PRES/GSENSE continuity at test.

## 6. Cost and RD-LITE-500
- The B2B removal saving in RD-LITE-500 (J2 + J8, 144 THT joints, stack hardware) already assumed that the CPU_PRESENT parts stay fitted. P1 confirms that assumption, so **RD-LITE-500 figures are unchanged** (best case S2 ≈ $16.54 / 546 THB @500 without ECO-PWR-1). No new saving is counted.
- P1 adds two vias and one Kelvin trace; no BOM change.

## 7. Requests to the reviewer
1. Accept P1 as the single-PCB CPU_PRESENT concept (no reduction of protection; H1/H2 eliminated by construction).
2. Decide whether P2 (module-presence via isolated GND pads) should be investigated with Espressif, or closed.
3. Confirm that RL-R1 is then closed for RD-LITE-500, and that S2 stays a post-Prototype-5 option (no hardware revision now).
