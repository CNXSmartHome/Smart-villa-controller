# RD-165: independent review package (EVT-R7D)

**Scope:**
- Branch `hardware/svc100-din-evt-r7d-claude`, from `bf47960`. All earlier checkpoints are kept.
- Board `svc100_din_main_evt.kicad_pcb`, SHA-256 `508c0e4adb84db66b847a25b6ffbe0a686047ef2ba1e6b873287f0d2e18b4967`. This is the board under review; **R7D made no PCB copper change**.
- Canonical `43c4f86` untouched. SVC-200 and RoomBus untouched.
- The package is assembled **locally only** (no upload).

## 1. Native KiCad checks (KiCad 10.0.4, run 2026-12-20)

| Check | Result | Evidence |
|---|---|---|
| Native DRC (SWIG backend) | **0 errors**; 129 warnings, all `lib_footprint_mismatch` (library `svc_din`) | `R7D_drc_violations_swig.json`, `R7D_drc_warnings_breakdown.txt` |
| Unconnected items | **0**: none reported by DRC. Independent union-find over pads, tracks, vias and zone fills finds 0 split nets over 110 nets with pads and 0 isolated copper items. | `R7D_board_checks_vs_f8b7aa4.json` → `connectivity` |
| ERC (fresh) | **0 violations** (0 errors, 0 warnings) | MCP run_erc log in this report |
| Schematic → netlist export (fresh, kicad-cli) | `R7D_sch_export.net` | |
| Netlist parity (fresh export vs board) | **0 mismatches**; 542 schematic nodes / 525 netted board pads (the difference is the schematic's unconnected-pin nets); only H1–H3 board-only | `R7D_board_checks_vs_f8b7aa4.json` → `parity` |
| MAINS identity vs `f8b7aa4` (EVT review baseline) | **identical**: symmetric difference 0.000000 mm² on all 6 layers (pads, tracks, vias, MAINS zone fills) | → `mains_identity_vs_ref` |
| Copper diff vs `f8b7aa4` (tracks/vias, all nets) | **none**. The LAN_3V3 overlap removal in R7C has zero area. | → `track_via_copper_diff_vs_ref` |
| Placement diff vs `f8b7aa4` | none (202 footprints) | → `placement_diff_vs_ref` |
| Zone fill area vs `f8b7aa4` | GND In1/In4 −3.835 mm² each (J6.6 thermal reliefs, R7C C7); GND F.Cu −0.024 mm² (refill) | → `zone_fill_area_change_mm2` |
| iso_check (MAINS copper → all other copper) | PASS-SCREEN, ≥ 8.500 mm on all layers (unchanged since R7C) | `R7C_iso_check.txt` |
| 129 warnings by type | 129 × lib_footprint_mismatch: 37 R_0603, 30 TestPoint, 13 C_0603, 8 SOT-23, 5 SMDIP-4, 5 SOD-323F, 5 SOD-123, 4 D_SMA, 4 R_2512, 3 MountingHole, 3 Fuse_1206, 2 SOD-123F, 2 C_1206, J1, J2, J3, SW1, BT1, R64, D20, U16 | `R7D_drc_warnings_breakdown.txt`, `R7D_lib_mismatch_diff.txt` (confirmed causes for top-side parts; B-side causes OPEN) |

**kicad-cli `pcb drc --schematic-parity`** was not reachable from the analysis VM. Parity was instead checked against a fresh kicad-cli netlist export plus a script. A native parity run from the KiCad GUI is still recommended.

## 2. Package contents (`_review_export/R7D_review_package/`)

| Item | File |
|---|---|
| BOM (fresh export, grouped by Value/Footprint/MPN) | `R7D_BOM_main.csv` (199 parts; DNP: BT1, U5, D39 and the C4/C7/… group; 30 lines without MPN, mostly test points and D39) |
| Placement | `R7D_placement.csv` |
| Assembly drawing | `R7D_assembly_drawing.pdf` (F/B Fab + Silk + Edge, pad outlines, title block) |
| Insulation map | `R7D_insulation_map.png` + RD-160 tables |
| Board checks | `R7D_board_checks_vs_f8b7aa4.json`, `R7D_drc_*`, `R7D_lib_mismatch_diff.txt` |
| Mechanical | `svc100_din_assembly_r7d_T2_FPC.step`, `eval_r7d_*.json`, `R7D_variant_comparison.txt`, print STL/STEP |
| Reports | RD-160 … RD-165 markdown, R7C reports, REPORT-EVT-R7.md |
| Board + rules | `svc100_din_main_evt.kicad_pcb`, `.kicad_dru`, `R7D_sch_export.net` |
| Manifest | `SHA256.txt` |

## 3. Deviations and open items register

| ID | Item | Status |
|---|---|---|
| RD-136 | Scripted, free-angle routing | **Closed with evidence** (R7C); reviewer sign-off pending |
| RD-152 | R56.2 solid zone connection | Deviation recorded |
| R7 C1 | C62 board land larger than the Murata land | Deviation; approve before BOM freeze |
| R7C C7 | J5 shield solid (ESD); J6.6 per-layer thermal via DRU zone-connection rules | Accepted design choice; documented |
| RD-154 | USB ESD option C (stubs 22.1 / 16.0 mm), EVT only; option A on ESD failure | ESD test not run |
| R7 C4/C5 | SPI 10 MHz default / 20 MHz ceiling; no MISO resistor without SI evidence | Firmware done; SI measurement pending |
| 129 warnings | Footprint copies differ from the library (no "update all") | Listed; B-side causes OPEN |
| DFM | 0.2 mm module vias; CPL offsets of J5/U2; 0.8 mm silk text; 30 BOM lines without MPN (TPs, D39) | OPEN for the assembler |
| **F1** | LAN parts above relay contact halves | **T2 solves it in CAD**; adapter-PCB + J9 changes **not yet made** |
| F2/F3 | Ribbon / harness restraint | Cover clips proposed (RD-163) |
| **F4** | Relay creepage 6.0 < 6.4 mm (project) | Assessor decision; alternatives in RD-161 |
| F5 | PS1 insulation evidence | OPEN |
| F6 | Production enclosure material | OPEN |
| **F7 (new)** | BT1 (DNP now) under the PS1 input half, through the PCB only | OPEN for RTC builds |
| Strict items | HMI harness, J6, U2 and U.FL next to relay **coil** ends; screw2 next to the PS1 DC end | Depend on component approvals |
| Antenna | GW.15.2113 HOLD; FPC preferred (3.0 dBi dipole, outside the grant's dipole limit for FCC/CE reuse); GW.11.A113 fallback | RF measurement pending |
| Regulatory | NBTC SDoC (TS 1035-2562) needs the company registration; TISI classification TO CONFIRM | RD-164 |

**Gate status (unchanged):**
- PCB fabrication: **NO-GO**
- Energisation / 230 VAC: **NO-GO**
- External upload: **NO-GO**
- Safety gate: **NOT closed**. CAD evidence alone does not close it.
- Production: **NO**
