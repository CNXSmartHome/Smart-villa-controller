# RD-194 — Manufacturing package revalidation (R7H)

**ENGINEERING REVIEW — NOT FOR FABRICATION.** PCB fabrication and assembly are NO-GO. Nothing is sent to a factory without approval (RD-186).
Package: `_review_export/R7H_mfg_pkg/`. Kept local, not uploaded. SHA-256 manifest: `R7H_SHA256SUMS.txt`.
Source: R7G baseline (main `117a9748…`, unchanged) plus the R7H RD-190 change (HMI J8 attribute `dnp`). **RD-191 candidate C is not in this package.**

## 1. Re-exported from the real files (KiCad 10.0.4, kicad-cli through MCP)

| Board | Gerber | Drill | BOM | CPL | Assembly drawing |
|---|---|---|---|---|---|
| main (6 layers, 100 × 85 mm, 1.54 mm) | 13 layers + job | PTH/NPTH + maps | raw / grouped / wifi / lan | `main_cpl_all` (with DNP, reference), **`main_cpl_lan`** (165 rows), **`main_cpl_wifi`** (154 rows) | F.Fab/B.Fab/Edge, DNP crossed out |
| lan_adapter (2 layers, 32 × 19.2 mm) | 9 + job | PTH/NPTH | raw / grouped | 5 rows | ✓ |
| hmi (2 layers, 80.1 × 24 mm) | 9 + job | PTH/NPTH | raw / grouped | `hmi_cpl_all`, **`hmi_cpl_assembly`** (14 rows, J8 removed) | ✓ |

**Comparison with R7G (excluding the timestamp lines in each file):** every Gerber and drill file of all 3 boards is **identical to R7G**, so the copper did not change. The main/adapter/HMI BOMs are identical. The difference is in the CPLs: R7H gives a separate CPL per variant, and the HMI CPL is cut to remove J8 (DNP).

## 2. BOM / DNP / CPL — per-reference checks (`tools/bom_integrity.py`)

| Run | Result |
|---|---|
| main LAN: sch ↔ PCB ↔ BOM raw/grouped/lan ↔ CPL lan, must-fit C4 (bootstrap) C7 C12 C21 C24 C17 C30 U1 L1, Wi-Fi variant BOM | **PASS** |
| main Wi-Fi: CPL wifi checked against the variant's DNP set (new option `--cpl-variant`) | **PASS** |
| lan_adapter | **PASS** |
| hmi (J8 DNP matches sch/PCB/BOM/CPL) | **PASS** |
| **Negative control:** a BOM exported with `groupBy=Reference` (mixed DNP within one group, like R7F) | **FAIL (3), as expected.** The tool catches the problem. The file is kept as `NEGATIVE_groupby_reference_DO_NOT_USE.csv` |

DNP truth: main = BT1, C25, D39, U5. The Wi-Fi variant also leaves out J9, U17, U18, C61–C63, R122, R124–R126, R132. HMI = J8. Adapter = none.
Regression tests: 7/7 pass (added `test_variant_cpl`).

**What happened in this round (recorded honestly):** the first BOM export used `groupBy=Reference`. That grouped all C, D and U parts into one line each, and the line was marked DNP whenever any member was DNP — the same R7F pattern. The tool caught it right away, so the BOM was exported again grouped by Value+Footprint+MPN+DNP. **Rule for the factory release:** always run `bom_integrity.py` against the BOM actually being sent.

## 3. DRC (reported as-is, nothing suppressed)

| Board | Errors | Warnings | Unconnected | Detail |
|---|---|---|---|---|
| main | 0 | 6 | 0 | All 6 are `lib_footprint_mismatch` (same as R7G). "Update footprints from library" was not run, per the rule |
| lan_adapter | 0 | 0 | 0 | — |
| hmi | 0 | 8 | 0 | 5 × `lib_footprint_mismatch`, 3 × `nonmirrored_text_on_back_layer` (same as R7G) |

## 4. DFM / DFA findings for review (not fixed in this round)

| # | Finding | Impact | Proposal |
|---|---|---|---|
| M1 | **No fiducials on any of the 3 boards** (main is double-sided SMT: 63 top / 90 bottom) | The pick-and-place machine has to rely on tooling holes/pads → placement risk | Add 3 global fiducials per side on main (1 mm Cu, 2 mm mask opening), or use panel fiducials from the assembler. **A layout change needs approval** |
| M2 | Main board process: bottom SMT (90 parts) → top SMT (63) → THT (J1, J2, J3, J6, J9, JP1, K1–K4, PS1, RV1) | Wave soldering is not possible with bottom SMT fitted | THT by **selective soldering or hand soldering** with a fixture. Mains-side joints (J1, K1–K4, PS1, RV1, F1/F2 if THT) need inspection to IPC-A-610 Class 2 minimum (Class 3 barrel fill recommended for the mains side). Record it in the traveler |
| M3 | PS1 THT is fitted **after** the SELV jig test T3a (RD-192) | Order: SMT → THT except PS1 → jig T1–T3a → fit PS1 → T3b + the rest | Update the traveler |
| M4 | Part origins within 3 mm of the edge: TP6, J5, R55, C9 (main) | Needs a 3–5 mm rail / panel | Panel with breakaway rails |
| M5 | Smallest TP pitch 2.74 mm (TP20–TP24) | Fixture probes P75 OK | — |
| M6 | Main min drill 0.2 mm (12 holes) / vias 0.25–0.3 | Check against the fab's capability (6-layer, 0.2 mm mech) | Confirm with the fab before ordering |
| M7 | HMI J7 is stored X-mirrored (geometry = rot 180) | Copper/pins OK; CPL rotation may be read wrong | J7 is THT and not in the pick-and-place → manual only. Note in the traveler |
| M8 | U2 has 12 thru-hole EP vias | Solder wicking through the vias | Tent/plug vias per the fab notes (R7G FAB NOTES) |

## 5. Consistency of the 3 boards
- **J6 (main) ↔ J7 (HMI):** 10-pin PH, same pin order (1 +3V3 … 10 RLY4). Note: if RD-191 candidate C is adopted, J6.7–10 become NC and the HMI relay LEDs go dark (interface doc §14a).
- **J9 (main) ↔ LAN adapter:** BOM/CPL variants consistent (the Wi-Fi variant leaves out J9 and the LAN group). The adapter is fitted only for the LAN variant.
- The layer count / thickness in each gbrjob matches the stackup: main 6L 1.54 mm, adapter/HMI 2L 1.6 mm.

## 6. Status
CAD/export: **PASS-SCREEN** (reproducible from real files, no hidden warning). **Not** a manufacturing approval. Open items: M1, M2/M3 (traveler), plus the safety gates (RD-195).
