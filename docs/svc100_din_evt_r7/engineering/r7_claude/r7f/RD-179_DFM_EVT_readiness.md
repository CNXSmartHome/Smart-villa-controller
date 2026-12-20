# RD-179 — Final DFM and EVT readiness (R7F)

> **SUPERSEDED / DO NOT USE for BOM or DNP (EVT-R7H RD-190):** the DNP list in §2 is wrong (grouped-BOM artifact). Real DNP = BT1, U5, C25, D39. See `evidence/SUPERSEDED_DO_NOT_USE.md`.


**All results below are CAD/file checks run locally on the Mac (KiCad 10.0.4). Nothing was uploaded, nothing was ordered, nothing was powered.**
Physical results: **none exist yet.** Fabrication and 230 VAC: **NO-GO.**

Boards checked (R7F, after RD-173):
| Board | File | sha256 (first 16) |
|---|---|---|
| Main | `hardware/kicad/rd140_claude/svc100_din_main_evt.kicad_pcb` | 9920816fa56afd90 |
| LAN adapter | `hardware/kicad/svc100_lan_adapter/svc100_lan_adapter.kicad_pcb` | c4c40b9c3bca0430 |

Local fabrication outputs: `_review_export/R7F_fab_local/` (not committed, not uploaded); SHA-256 of all 39 files in `evidence/R7F_RD179_fab_local_SHA256.txt`.
Checks log: `evidence/R7F_RD179_local_checks.txt`; scripts in `evidence/scripts/`.

## 1. Results table — CAD class only

| # | Check | Main | Adapter | Result (CAD) |
|---|---|---|---|---|
| 1 | DRC errors | 0 | 0 | PASS-SCREEN |
| 2 | DRC warnings | 6 (lib_footprint_mismatch, all intentional, §3) | 0 | ACCEPTED-WITH-EVIDENCE |
| 3 | Unconnected pads | 0 | 0 | PASS-SCREEN |
| 4 | Schematic ↔ board parity (DRC "Footprint errors") | 0 | 0 | PASS-SCREEN |
| 5 | ERC | 0 / 0 / 0 | 0 / 0 / 0 | PASS-SCREEN |
| 6 | BOM ↔ board refs/value/footprint | 199 refs, 0 mismatch | 5, 0 | PASS-SCREEN |
| 7 | CPL ↔ board side + rotation, SMD pad layer vs side | 169 rows, 0 mismatch (30 TP test pads excluded by attribute) | 5, 0 | PASS-SCREEN |
| 8 | Drill file ↔ board holes (per diameter) | PTH counts match; 0.6 mm: 4 round + 4 J5 USB-C slots; NPTH 0.65 ×2 + 3.2 ×3 | PTH 0.7 ×16, 1.0 ×12 | PASS-SCREEN |
| 9 | Gerber set complete / well formed | 6 Cu + mask/paste/silk ×2 + edge, all end `M02`, edge 4 segments, job 6 layers 1.538 mm | 2 Cu set, job 1.6 mm | PASS-SCREEN |
| 10 | MAINS identity vs R7E baseline b22761c | 126/126 items identical (tracks, arcs, vias, zone outlines, MAINS pads) | n/a | IDENTICAL |
| 11 | All copper + pads vs R7E | only J9: 16 pads × drill 0.65 → 0.70 (RD-173) | only J1: same | as intended |
| 12 | Insulation copper check (M1) | MAINS copper and every pad size unchanged → R7E result (≥ 8.5 mm all layers) still applies | — | PASS-SCREEN (inherited, CAD) |
| 13 | RV1 finished hole | **0.8 mm ×2 in the PTH file — RD-175 FAIL still in the baseline**; fix exists only as a candidate | — | **BLOCKER** |

## 2. BOM / CPL / assembly
- DNP (21): BT1, U5 (RTC — consistent with RD-176 "RTC disabled"), D39, C4, C7, C10–C12, C15, C17, C21, C23–C25, C30–C35, C63. The CPL still lists DNP parts; the assembler must take DNP from the BOM column (or re-export with *exclude DNP*). Wi-Fi vs LAN population split as in R7E (`R7E_BOM_WIFI.csv`, `R7E_BOM_LAN.csv`).
- 30 test pads (TP1–TP30) are bare copper, excluded from BOM/CPL by attribute — correct.
- **Bottom side: 123 parts.** CPL rotation = KiCad footprint angle, side = bottom, all SMD pads on B.Cu for every bottom part (R7E flip normalisation held). Assembler convention differs between houses (KiCad bottom rotation is *viewed from the top*). **Action:** at quotation, state "KiCad CPL, bottom viewed from top, do not mirror rotation", and require a first-article pin-1 check of all polarised bottom parts (diodes, ICs, electrolytics).
- Assembly drawing `assembly.pdf` (F.Fab / B.Fab, pad outlines, DNP crossed out) generated locally for both boards.

## 3. The six warnings (main board), with evidence
| Ref | Footprint | Why it differs from the library | Evidence | Decision |
|---|---|---|---|---|
| J1 | MKDS-1,5-9-5.08 | pad-1 round-rect ratio (pin-1 identification), local override | R7E RD-171 fpcmp | intentional |
| J2 | PT-1,5-8-3.5-H | pin-1 silk mark moved 0.8 mm to clear the board edge | RD-171 | intentional |
| J3 | PT-1,5-3-3.5-H | same | RD-171 | intentional |
| H1, H2, H3 | MountingHole_3.2mm_M3 | `board_only`, local override | RD-171 | intentional |
No DRC rule was disabled or changed to get this result. The "Ignored checks" list in the report (courtyard missing, track endpoint not centred on via, tuning profile, footprint filters, component type) is the project setting carried from R7E; unchanged in R7F.

## 4. Open items that block a fab release (separate from CAD)
1. RV1 drill (RD-175) — approve candidate or choose another part.
2. F4 / M2, M4, M5, M10 assessor decisions (RD-178).
3. VDE 137575 and PS1 61558 certificate texts not retrieved.
4. Codex review of the relay keep-alive firmware (RD-176).
5. Physical tests M8, M11, M12 — none done.

## 5. Staged EVT assembly and test plan (to run only after the gates above are released)

Each stage has an exit criterion; do not proceed on a failure. **Stages 0–5 use SELV only (bench 5 V / USB). Stage 6 needs the independent safety approval first.**

| Stage | What | Supply | Exit criterion |
|---|---|---|---|
| 0 | Incoming inspection: bare-board check vs Gerbers (hole sizes incl. J9 0.70, RV1), relay MPN/label, PS1 label shows EN 61558 (RD-174 condition) | none | records filed |
| 1 | Assembly of SELV parts only; **PS1, RV1, F1/F2, K1–K4 and J1 not fitted** | none | visual + AOI, bottom pin-1 first article |
| 2 | Power rails from bench 5 V via current-limited supply (100 mA → 500 mA): 3V3, PSU_OK, Q9 USB path | 5 V bench | rails within spec, no hot spots |
| 3 | Firmware flash via CH340 (`sdkconfig.defaults.svc100din`), boot log, RG-RF1 check, strap levels IO12/IO2/IO15/IO5 measured | USB | boot OK, IO12 low at reset |
| 4 | Relay drive **without relays**: dummy load on coil pads; scope RLY_ARM, U16 Q, RLY_INH, RLY_5V; measure '123 width; fault-inject control-task stall → RLY_5V off ≤ 1 s; EN reset → off | 5 V bench | timings recorded vs RD-176 |
| 5 | Fit K1–K4; coil operation only, contacts unloaded (SELV), DI/PULSE/RS485/LAN/Wi-Fi functional; conducted RF (RD-177) | 5 V bench | functions + RF numbers |
| 6 | **Only after independent safety approval:** fit PS1/RV1/fuses/J1; insulation resistance + electric strength on the unit; then first mains power-up through an isolating transformer and RCD, limited load, in an enclosure | 230 VAC (gated) | assessor-defined |
| 7 | Load tests (4 × rated), temperature rise, EMC pre-scan, radiated RF | 230 VAC (gated) | assessor/lab |

## 6. Statement
CAD screening for R7F is clean except the known RV1 hole (BLOCKER). This is **not** a fabrication release, not a safety approval and not production readiness. No production tag was created.
