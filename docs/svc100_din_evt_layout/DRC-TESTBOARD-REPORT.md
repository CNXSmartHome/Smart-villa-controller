# DRC test board result (KiCad 10.0.4 DRC, rules svc100_din_main_evt.kicad_dru)

| Test | Rule | Nets | Gap mm | Expected | KiCad | Result | KiCad message |
|---|---|---|---|---|---|---|---|
| TR_FAIL | R | AC_L-GND | 8.40 | flag | flagged | OK | creepage: Creepage violation (rule 'R creepage: MAINS to SELV nets (no-net items excluded: J1 spacers, rule areas, NPTH)' creepage 8.5000 mm; actual 8.4000 mm)<br>clearance: Clearance violation (rule  |
| TR_PASS | R | AC_L-GND | 8.60 | pass | clean | OK |  |
| TF2_FAIL | F2 | AC_L-AC_N | 3.10 | flag | flagged | OK | creepage: Creepage violation (rule 'F2: different MAINS nets' creepage 3.2000 mm; actual 3.1000 mm)<br>clearance: Clearance violation (rule 'F2: different MAINS nets' clearance 3.2000 mm; actual 3.100 |
| TF2_PASS | F2 | AC_L-AC_N | 3.30 | pass | clean | OK |  |
| TF1_FAIL | F1 | COM-OUT1 | 2.90 | flag | flagged | OK | creepage: Creepage violation (rule 'F1: inside MAINS_SW' creepage 3.0000 mm; actual 2.9000 mm)<br>clearance: Clearance violation (rule 'F1: inside MAINS_SW' clearance 3.0000 mm; actual 2.9000 mm) |
| TF1_PASS | F1 | COM-OUT1 | 3.10 | pass | clean | OK |  |
| TF2x_FAIL | F2x | AC_L-COM | 3.10 | flag | flagged | OK | creepage: Creepage violation (rule 'F2: different MAINS nets' creepage 3.2000 mm; actual 3.1000 mm)<br>clearance: Clearance violation (rule 'F2: different MAINS nets' clearance 3.2000 mm; actual 3.100 |
| TF2x_PASS | F2x | AC_L-COM | 3.30 | pass | clean | OK |  |
| TRsw_FAIL | Rsw | OUT2-+3V3 | 8.40 | flag | flagged | OK | creepage: Creepage violation (rule 'R creepage: MAINS to SELV nets (no-net items excluded: J1 spacers, rule areas, NPTH)' creepage 8.5000 mm; actual 8.4000 mm)<br>clearance: Clearance violation (rule  |
| TRsw_PASS | Rsw | OUT2-+3V3 | 8.60 | pass | clean | OK |  |
| TR_INNER_FAIL | R (inner layer In1.Cu zone) | AC_L-GND | 8.40 | flag | flagged | OK | creepage: Creepage violation (rule 'R creepage: MAINS to SELV nets (no-net items excluded: J1 spacers, rule areas, NPTH)' creepage 8.5000 mm; actual 8.4000 mm)<br>clearance: Clearance violation (rule  |
| TR_INNER_PASS | R (inner layer In1.Cu zone) | AC_L-GND | 8.60 | pass | clean | OK |  |
| TEDGE_FAIL | MAINS to board edge | AC_N-Edge.Cuts | 0.90 | flag | flagged | OK | copper_edge_clearance: Board edge clearance violation (rule 'MAINS to board edge' clearance 1.0000 mm; actual 0.9000 mm) |
| TEDGE_PASS | MAINS to board edge | AC_N-Edge.Cuts | 1.10 | pass | clean | OK |  |
| HTEST_FAIL | MAINS to mounting hole | COM-NPTH | 6.30 | flag | flagged | OK | hole_clearance: Hole clearance violation (rule 'MAINS to mounting holes (screw heads are accessible metal)' clearance 6.4000 mm; actual 6.3000 mm) |
| HTEST_PASS | MAINS to mounting hole | COM-NPTH | 6.50 | pass | clean | OK |  |
| TDEF_FAIL | Default 0.2 mm | +3V3-GND | 0.15 | flag | flagged | OK | clearance: Clearance violation (netclass 'POWER' clearance 0.2000 mm; actual 0.1500 mm) |
| TDEF_PASS | Default 0.2 mm | +3V3-GND | 0.25 | pass | clean | OK |  |

Overall: **ALL TESTS MATCH** (18 tests). lib_footprint_issues (TEST footprints are not in a library) and track_dangling (inner-layer test tracks are intentionally unconnected) warnings ignored. Edge violations are matched by measured value because KiCad reports them at the outline corner.
