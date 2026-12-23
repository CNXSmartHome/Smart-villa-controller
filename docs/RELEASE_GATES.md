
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
| 230 VAC (RG-D-MAINS) | NO-GO | SD-1 (FR10GG50V2 coordination evidence, coil inrush), SD-2, SD-6 (CHINT data or lab EVT-14; [RD-A16, 2026-12-23] replaced by the multi-brand contactor qualification requirement in docs/svc100_din_r8/dc_contactor/R8_DC_CONTACTOR_STUDY.md §10 — OPEN), EVT-10..15 in an approved laboratory |

## SVC-100 DIN — release stages from R1.3c (RD-19, 2026-12-15) — supersedes the DIN gate tables above

The earlier tables made schematic approval depend on EVT results that need a prototype, which needs an approved schematic (circular). From R1.3c each stage has its own entry criteria. No stage authorizes the next one; each needs its own review. Branch `hardware/svc100-din-r1.3c`, no release tag.

| # | Stage | Entry criteria (all required) | Status 2026-12-15 | Authorizes |
|---|---|---|---|---|
| 1 | **Prototype schematic release** (EVT candidate) | ERC 0; netlist assertions pass and independently re-run; all pinouts at level B or better; open questions recorded as EVT items, not as blockers; BOM with assembly alternatives | **READY FOR REVIEWER DECISION** (R1.3c: ERC 0/0, 168/168, 0 level-C parts; options A/B/C in BOM-ALTERNATES) | layout work on the prototype |
| 2 | **PCB layout + independent safety design review** | stage 1; placement + routing to `pcb_rules_proposed.kicad_dru`; DRC clean; creepage/clearance audit on real copper; assembler confirms land patterns (RD-18) and double-sided assembly; independent safety reviewer signs the layout | **NOT STARTED** - only a preliminary placement exists (placement_r13c); final routing NO-GO | ordering low-voltage prototype PCBs |
| 3 | **Low-voltage prototype fabrication** | stage 2 signed; U16 and other long-lead parts received (RD-14); fab/assembly package checked | NOT STARTED | building EVT boards; **no mains parts energized** (PS1 may be fitted but not connected to 230 V) |
| 4 | **Low-voltage EVT** | stage 3 boards; EVT-01..09, 01c, 03b, 04/04b/04c, 06/06c/06d/06g on bench 5 V / USB | NOT STARTED | choice of production pull-up option; firmware work on hardware |
| 5 | **Mains safety validation** by an approved, qualified laboratory | stage 4 passed; SD-1 (coordination evidence), SD-2 (product standard), SD-6 (coil data) closed or covered by lab tests; EVT-10..15, 13a | NOT STARTED - SD-1, SD-2, SD-6 **OPEN** | 230 VAC operation of prototypes inside the lab only |
| 6 | **Production design freeze** | stages 1-5 closed; production BOM option fixed; vendor data on file; DFM/DFT | NOT STARTED | production |

Current summary: Architecture GO; Preliminary placement GO; Prototype schematic release (stage 1) READY FOR DECISION; Final PCB routing NO-GO; Production NO-GO; 230 VAC NO-GO.

## SVC-100 DIN EVT layout (RD-21..RD-26, 2026-12-15) - branch `hardware/svc100-din-evt-layout`, no tag

| # | Stage | Status 2026-12-15 | Remaining before the stage can be signed |
|---|---|---|---|
| 1 | Prototype schematic release | R1.3c kept unchanged (RD-21); option A baseline, B/C EVT alternatives | production input option not selected (needs EVT-06/06c/06g) |
| 2 | PCB layout + independent safety design review | **IN PROGRESS** - placement done (0 courtyard overlaps), MAINS routed, MAINS_ISO all-layer keep-out, DRC 0 errors on the unrouted board, custom rules validated on the test board (18/18), main/HMI split verified | SELV routing (Freerouting blocked: no Java on the Mac); SD-2A decision (relay coil/contact and PSU OVC can change footprints); assembler DFM + land-pattern evidence (42 footprints PENDING); fiducials, silkscreen; reviewer decisions in LAYOUT-REVIEW-BRIEF.md; independent safety reviewer signature |
| 3 | Low-voltage prototype fabrication | **NO-GO** | stage 2 signed; U16 received; PCBA quotation/DFM |
| 4 | Low-voltage EVT | NOT STARTED | stage 3; add RD-25 items (timing at -10/85 C, clamp leakage at 85 C, unpowered rail resistance, UPR at -10 C) |
| 5 | Mains safety validation | **NO-GO** - SD-1, SD-2A, SD-2B, SD-6 OPEN | approved lab |
| 6 | Production design freeze | **NO-GO** | all of the above; SD-2B |

Evidence: `docs/svc100_din_evt_layout/` (LAYOUT-REVIEW-BRIEF.md is the index).

## SVC-100 DIN EVT-R2 (RD-27..RD-35, 2026-12-15) - branch `hardware/svc100-din-evt-r2`, no tag

Reviewer status for baseline ca31aae: architecture GO; 4-layer stack-up approved in principle; placement GO; SELV routing development GO; final mains routing, fabrication, 230 VAC: NO-GO.

| # | Stage | Status 2026-12-15 (EVT-R2) | Remaining |
|---|---|---|---|
| 1 | Prototype schematic release | R1.3c + DNP clamp D39 (RD-30): ERC 0, assertions 169/169, split PASS | production input option (EVT) |
| 2 | PCB layout + independent safety design review | **IN PROGRESS** - placement v4, MAINS routed (2 inner chains), DRC 0 errors unrouted, rule test board 37/37, footprint audit 0 copper differences, enclosure no interference | SELV/critical manual routing (RD-32); RD-31 decision on inner-layer MAINS (approve solid insulation or re-design MOV row); manufacturer stack-up + Ethernet impedance; 42 land-pattern rows; fiducials, silkscreen, panel; THT keep-out (58 parts); opto max height; SD-2A; abnormal-heating/barrier assessment (RD-29); independent clearance/creepage audit |
| 3 | Low-voltage prototype fabrication | **NO-GO** | stage 2 signed; PCBA DFM + quotations; U16 received |
| 4 | Low-voltage EVT | NOT STARTED | stage 3 |
| 5 | Mains safety validation | **NO-GO** - SD-1, SD-2A, SD-2B, SD-6 OPEN | approved lab |
| 6 | Production freeze | **NO-GO** | all above |

## SVC-100 DIN EVT-R3 (2026-12-15) - branch `hardware/svc100-din-evt-r3` (EVT-R2 = 23fc5f6 unchanged), no tag
| # | Stage | Status | Remaining |
|---|---|---|---|
| 1 | Schematic | RV2-RV5 removed (external coil suppression, to be confirmed with SD-6); ERC 0, 169/169, split PASS | reviewer/safety confirmation of the external suppressor requirement |
| 2 | Layout + safety review | **IN PROGRESS** - MAINS outer-only, routed MAINS >= 3.59 mm to other MAINS, SELV >= 8.5 mm (pours at the rule); HMI fully routed (0 errors, 10 vias); **Main SELV NOT complete (174 unconnected pads)** | manual routing; thermals/islands; return-path review; stack-up/impedance; DFM items; independent audit |
| 3-6 | Fabrication, EVT, mains validation, production | **NO-GO** | as before |

## EVT-R4b (modular LAN) - branch hardware/svc100-din-evt-r4
| Gate | Status | Class |
|---|---|---|
| Schematic: ERC 0, check_netlist 154 PASS, split 199+15=214 | PASS | G |
| GPIO map unchanged | PASS | G |
| TPS22918 pin map | PASS | D+G |
| SPI backfeed barrier (U18 74LVC125A IOFF) | PASS in netlist; hardware OPEN | G / M |
| MAINS copper identical to R3, insulation rules unchanged, 0 clearance/creepage errors | PASS | G |
| Main PCB fully routed (2L or 4L) | OPEN (2L 140, 4L 116 missing links) | G |
| LAN module mechanical fit in enclosure | OPEN (not demonstrated) | C/A -> M |
| Adapter PCB | OPEN (module header pitch to measure) | M |
| Production release | NOT AUTHORIZED | |

## EVT-R5 (reviewer RD-49..RD-54) - branch hardware/svc100-din-evt-r5
| Gate | Status | Class |
|---|---|---|
| RD-49 PSU_SENSE corrected (3.012 V), worst-case margins and timing | DONE (brown-out edge not guaranteed -> firmware ADC threshold) | C |
| RD-49 backfeed protection complete | NOT CLAIMED - hardware validation open | M |
| RD-50 J9 = CNX LAN Expansion Interface V1.0; EXPECTED-PIN-NETS rebased, 0 unexpected differences | PASS | G |
| RD-52 2L archived; 4L retained; published stack-up documented | DONE; order-specific stack-up OPEN | D / M |
| RD-53 SELV re-placement + placement DRC | OPEN | |
| RD-54 4L fully routed, no starved thermals / dangling / unintended islands | OPEN (116 links) | |
| RD-51 adapter PCB, bracket, front RJ45 opening, blanking insert, enclosure STEP | OPEN (physical module dimensions M) | M |
| SD-1, SD-2A, SD-2B, SD-6, contactor suppression | OPEN | |
| PCB fabrication / 230 VAC | NO-GO | |
