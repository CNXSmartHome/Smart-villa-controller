# Pre-build safety assessment pack (checklist item 1.6) — prepared, not sent

Goal: get the assessor's **written permission to build 5 EVT units** (SELV bench + safety sample), before the PCB order.
This is **not** permission to energize at 230 V. That is checklist stage 2.

## What to send (once the user approves)
| # | Document | Path |
|---|---|---|
| 1 | Product description + interface spec (power, relay drive, inhibit) | `docs/SVC100-HARDWARE-INTERFACE.md` |
| 2 | Schematic PDF (export at send time) + netlist R7I | `hardware/kicad/rd140_claude/evidence_sch_r7i.net` |
| 3 | Gerber / assembly drawing / BOM (Wi-Fi) | `_review_export/R7I_mfg_pkg/` (SHA-256 manifest) |
| 4 | Insulation matrix M1–M14 + gates G1–G14 | `r7h/R7H_insulation_coordination_matrix.csv`, `r7h/RD-195_independent_review_preparation.md` |
| 5 | DRC rules (8.5 mm), DRC reports, no-net audit, copper diff R7I | `rd140_claude/svc100_din_main_evt.kicad_dru`, `r7i/evidence/*` |
| 6 | Component evidence: **CB DE 2-043198 (IECEE VALID)**, IRM-10 datasheet 2025-08-08, G5NB-EL datasheet, fuse/MOV | `r7i/evidence/vendor/`, RD-174/175/192 |
| 7 | Relay-drive single-fault analysis + HMI cable FMEA (74 cases) | `r7h/RD-191…`, `r7i/evidence/R7I_hmi_cable_fmea.csv` |
| 8 | Enclosure/mechanical, U.FL / screw distances | R7G RD-184, R7E RD-167 |
| 9 | Question list section B (13 questions) | `r7i/DFM_AND_ASSESSOR_QUESTIONS.md` |
| 10 | Test plan for the EVT (SELV jig, 230 V steps that wait for approval) | `evt_mfg/ASSEMBLY_AND_TEST_EVT.md` |

## Decisions needed from the assessor before ordering (minimum)
1. Product standard + OVC/PD (B1–B2).
2. MAINS layout acceptable for an EVT build (B3).
3. Whether the safety sample (unit #3) is enough for the tests they want, or more units are needed.

## Decisions that can come later (before 230 V / before the pilot)
B4–B13 (PS1 report, relay VDE, G4/G10/G14, HMI cable rating, GPIO2 series R, software class, pilot conditions).
