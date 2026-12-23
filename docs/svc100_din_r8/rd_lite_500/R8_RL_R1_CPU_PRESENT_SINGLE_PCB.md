# RD-LITE-500 RL-R1 — CPU_PRESENT on a single PCB (study, for focused review)

**Status:** study only. **Rev 1 (reviewer disposition on 23ae115): P1 accepted, P2 deferred, P3 rejected — corrections in §8; RL-R1 closed as architecture study once §8 is in, implementation and hardware verification OPEN.** Baseline (two-board R8), Prototype-5 (Standard), schematic and firmware unchanged. No hardware revision. Applies only to the RD-LITE-500 scenarios S1/S2 (single PCB).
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

## 8. Rev 1 — required changes (reviewer disposition on 23ae115)
### 8.1 Decisions
- **P1 accepted** for the SVC-100 Lite single PCB: CPU_PRESENT, GSENSE/GND_OK, PWR_OK, hardware keep-alive, fault latch and output inhibit all kept.
- **P2 deferred**: no contact with Espressif this round. ESP32 ground pads are **never** isolated or removed to save cost.
- **P3 rejected.**

### 8.2 Two different functions — corrected claims (replaces §2 H6 and §4 SP-02 / SP-06 wording)
| Function | What P1 gives | What P1 does **not** give |
|---|---|---|
| **Ground-continuity monitoring** (PRES1_N/PRES2_N corner ties + GSENSE) | detects an open PRES trace / corner via, and a positive DC offset (> 0.396–0.404 V) between the CPU-section measurement point and the power-section ground at U8 | — |
| **Module presence / solder integrity** | **nothing**: PRES1/PRES2 tie to the board ground plane, which exists whether or not the ESP32 module is fitted or soldered; GSENSE only sees an offset if the ground return through the module actually carries current and is degraded | missing module, lifted pins, open EP or partial solder are **not** detected by CPU_PRESENT. They are covered by (a) the safe defaults (pull-downs on every safety line → outputs OFF when the module does not drive) and (b) production inspection (§8.6) |
Corrected FMEA rows:
| ID | Fault | Effect | Safe? | Detection |
|---|---|---|---|---|
| SP-02 (corrected) | corner via to GND open | that PRES line HIGH → CPU_PRESENT 0 → outputs OFF | yes | immediate — detects the via/trace, **not** the module |
| SP-06 (corrected) | CPU-section ground **positive** offset > 0.4 V at the GSENSE point | GND_OK 0 → outputs OFF | yes | immediate |
| SP-06b (new) | CPU-section ground **negative** offset (CPU ground below power ground) | **not detected** by U8 OUTB (INB− is the over-voltage comparator); INB− below 0 V is outside the recommended range (abs. max −0.3 V) | gap | see §8.4 |
| SP-09 (new) | module EP open, module GND pins soldered | ground still returns through the pins; offset ≈ 0 → **not detected** (coverage not claimed) | no unsafe effect expected; thermal/RF degradation | X-ray (§8.6) |
| SP-10 (new) | module partly soldered (some signal pads open) | an open safety GPIO → its pull-down → that function OFF; an open GND pin → see SP-09 | yes for safety lines | functional test + X-ray |
| SP-11 (new) | GPIO back-feed: module unpowered (3V3 open at the module) while PCB logic is powered, or the reverse | logic inputs driven through ESP32 protection diodes; module may be phantom-powered through a pull-up | to verify | §8.5 V-2 |

### 8.3 Layout rule 1 corrected (replaces the 60 mm figure)
PRES1_N and PRES2_N terminate on **two separate GND vias placed as far apart as the real CPU-section area allows**, at least one on each side of the ESP32 module, **outside the antenna RF keep-out** (E12 decision still open), each via inside the module ground region, not on the same via cluster; the separation is recorded in the placement study, no fixed distance.

### 8.4 GSENSE — both polarities and the real measurement point
- Measurement point: the GSENSE Kelvin trace starts at **one stated via in the ESP32 module GND via field** (named in the placement study) and is compared against **U8 GND pin 2 in the power section**. The detector measures only the DC voltage between those two points.
- Today (R8 schematic) U8 detects **positive** offset only (INB− over-voltage comparator, OUTB → GND_OK). The unused comparator A (INA+, held high by R32) could detect a **negative** offset if GSENSE were level-shifted: e.g. a divider from +3V3 that biases INA+ at ≈ 0.8 V with GSENSE at 0 V, so a negative ground shift of ≈ −0.4 V pulls INA+ below V_IT and OUTA (open-drain) low, wired-AND with OUTB into GND_OK. **Proposal only** — a schematic change for the single-PCB study, needs focused review (threshold tolerance with the 3V3 tolerance, input range ≥ 0 V, filtering). Not applied.
- Until that is reviewed, the single-PCB claim is: **positive offset detected; negative offset not detected (gap SP-06b)**; open EP not covered (SP-09).

### 8.5 Single-PCB verification requirements (for the placement study and later EVT-Lite; no testing authorized now)
| ID | Requirement | Method |
|---|---|---|
| V-1 partial solder | outputs stay OFF / trip for every single open safety-GPIO pad and for the module unsoldered | jig with interposer or deliberately unsoldered samples (after the gate); analysis per pad list |
| V-2 GPIO back-feed | no unsafe state and no latch-up when the module 3V3 is open while the PCB logic is powered, and when PCB logic 3V3 is lost while the module is powered (USB) | analysis of every PCB-logic ↔ module net (pull-up/down values vs ESP32 IO clamp current), then bench |
| V-3 ground-plane fault | inject resistance between the CPU-section measurement point and the power ground (both polarities) and between corner vias; GND_OK / CPU_PRESENT trip points recorded | jig with a cut-and-strap test coupon or a dedicated test board |
| V-4 end-to-end shutdown | CPU_PRESENT 0 / GND_OK 0 / PWR_OK 0 → all outputs and rails OFF; time from the trigger to rail switch OFF and to contactor opening recorded against the fail-safe budget | scope, all channels ON |

### 8.6 Hidden-joint inspection
The ESP32 module EP and any bottom-terminated pads are hidden: **AOI alone cannot confirm them**. Production requires **X-ray** inspection of the module EP and castellated/bottom pads (sample plan to be set with the assembler), plus the electrical tests above. AOI remains for visible joints.

### 8.7 Status
RL-R1 **closed as architecture study** with §8. Implementation (placement study, the negative-offset proposal), V-1…V-4 and X-ray plan are **OPEN**. No hardware revision; Standard Prototype-5 untouched; the B2B-removal saving is not counted again (RD-LITE-500 unchanged).
