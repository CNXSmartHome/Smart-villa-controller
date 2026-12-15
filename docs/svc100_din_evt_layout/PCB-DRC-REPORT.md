# SVC-100 DIN EVT - PCB DRC report (RD-26)

KiCad 10.0.4, rules `svc100_din_main_evt.kicad_dru` + project design settings. Zones unfilled (pour fill is done after signal routing). Reports: `drc_report_unrouted.txt` in each project folder.

## Main PCB (placement + MAINS routing, SELV not routed)
| Type | Count | Severity | Assessment |
|---|---|---|---|
| clearance / creepage / hole / edge | **0** | error | after the creepage-rule fix described in INSULATION-MAP.md |
| courtyard overlap | 0 | error | - |
| unconnected pads | 436 | (reported separately) | expected: SELV routing not done |
| lib_footprint_mismatch | 142 | warning | 139 bottom-side footprints are flipped copies, KiCad reports them as differing from the library - expected for flipped parts, to be cleared with "update footprints from library" before release |
| silk_over_copper / silk_overlap / silk_edge | 175 / 118 / 3 | warning | silkscreen clean-up not done (layout-approval item) |
| lib_footprint_issues | 0 | warning | MountingHole_3.2mm_M3 added to svc_din.pretty (the 3 H1-H3 board-only footprints now report as lib_footprint_mismatch instead, because the board-only courtyards differ from the library part) |

## HMI PCB
0 errors; 5 lib_footprint_mismatch + 3 nonmirrored_text_on_back_layer warnings (J7 on B.Cu), 0 courtyard overlaps.

## Custom-rule validation (RD-24) - DRC test board
`hardware/kicad/svc100_drc_testboard/`, regenerated with the **current** main-board rule file (`gen_drc_testboard.py` reads it directly) and H-prefixed hole footprints, re-run 2026-12-15 (main board final DRC: 0 errors, 438 warnings): **18 of 18 cases behave as expected** (each FAIL case flagged by the intended rule, each PASS case clean). Report: DRC-TESTBOARD-REPORT.md.

## What this DRC does NOT show
- It is not a routed-board DRC: a clean result on 436 unrouted pads says nothing about the final SELV copper.
- DRC checks copper geometry against the rule values; the values themselves are assumptions until SD-2A fixes the product standard.
- Part-internal insulation (relays, PS1, optos) is outside DRC.
