# RD-190 — BOM integrity (per reference)

Tool: `tools/bom_integrity.py` (new). Regression tests: `tests/hw/test_bom_integrity.py` (6 tests, all pass).

## 1. Method
The check works **per reference designator**. It never trusts a grouped BOM line. For every reference it compares:
- **schematic**: all sheets; `dnp`, `in_bom` and `on_board` flags, footprint;
- **PCB**: footprint attributes `dnp`, `exclude_from_bom`, `exclude_from_pos_files`, `board_only`, and the footprint;
- **CPL**: fitted refs must be present; DNP or excluded refs must be absent;
- **every BOM CSV** (grouped or not): refs are expanded, including ranges such as `C10-C12`. A line marked DNP that contains a fitted reference is reported as a **MIXED GROUP** error. A line marked fitted that contains a DNP reference is also an error. Missing and duplicate refs are reported;
- **variants**: the extra DNP set per product variant, checked against that variant's BOM;
- **must-fit list**: references that must be fitted in every variant (for example C4).

## 2. Results (R7H, from the files on disk)
| Board / variant | Schematic DNP | PCB DNP | CPL | BOM (grouped + raw) | Result |
|---|---|---|---|---|---|
| Main, Wi-Fi + LAN | BT1, U5, C25, D39 | same | 165 rows, consistent | consistent; `main_bom_lan.csv` consistent | **PASS** |
| Main, Wi-Fi only | + J9, U17, U18, C61–C63, R122, R124–R126, R132 | (variant rule) | — | `main_bom_wifi.csv` consistent | **PASS** |
| Must-fit on main, every variant | C4, C7, C12, C17, C21, C24, C30, U1, L1 | fitted | present | present, not DNP | **PASS** |
| LAN adapter | none | none | 5 rows | consistent | **PASS** |
| HMI | J8 | **was not DNP on the PCB** → fixed (attribute only, no copper) | J8 excluded | consistent | **PASS after fix** |
| R7F `R7F_RD179_main_bom.csv` (control) | — | — | — | **MIXED GROUP**: the line is marked DNP but contains fitted C4, C7, C10–C12, C15, C17, C21, C23, C24, C30–C35, C63 | **FAIL (expected)**: the tool catches the R7F error on the real file |

## 3. C4 bootstrap capacitor
- C4 (100 nF, BST–SW of U1 AP63203) is **fitted** in the schematic, on the PCB (no `dnp`), in the CPL and in all BOMs (full, Wi-Fi, LAN).
- It is on the must-fit list, so a future export that drops it fails the check.

## 4. Why D39 is DNP
- D39 is a **contingency footprint** approved by the reviewer in RD-30 (EVT-R2): an optional rail clamp, anode GND, cathode +5V, SMA.
- The reviewer's conditions were:
  - default population **DNP**;
  - choose the exact diode only after verifying low-current forward voltage and hot reverse leakage.
- The reason was a model result of −0.301 V on +5V at −10 °C while unpowered. That is a model result, not a measurement.
- It stays DNP in EVT and has no MPN on purpose. It is to be decided after the measurement.
- Evidence: `docs/svc100_din_evt_layout/REVIEWER-DECISIONS-EVT-R2-ORIGINAL.md` (RD-30) and `EVT-R2-DELTA-REPORT.md`.

## 5. Regression tests (`tests/hw/test_bom_integrity.py`)
| Test | Case |
|---|---|
| `test_r7f_artifact_one_dnp_marks_whole_group` | one DNP member (C25) makes the grouped line read "DNP" → must be reported as MIXED GROUP naming C4 and C7 |
| `test_correct_grouping_passes` | DNP split into its own line → pass |
| `test_fit_group_containing_dnp_is_flagged` | a line marked fitted that contains a DNP ref → error |
| `test_must_fit_bootstrap` | a variant that makes C4 DNP → error |
| `test_missing_ref_and_range_expansion` | missing ref; `C10-C12` expansion |
| `test_schematic_pcb_dnp_mismatch` | DNP in the schematic but not on the PCB → error (the HMI J8 case) |

Run: `python3 -m unittest tests/hw/test_bom_integrity.py`

## 6. Superseded files
`docs/…/r7f/evidence/SUPERSEDED_DO_NOT_USE.md` marks as **SUPERSEDED / DO NOT USE**:
- the R7F BOM/CPL exports;
- the local package `_review_export/R7F_fab_local/` (a copy of the notice is placed inside it);
- the RD-179 DNP list;
- the R7E proposal-era variant BOMs.

RD-179 also carries a banner at the top.
