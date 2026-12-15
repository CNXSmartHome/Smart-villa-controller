# DRC test board result (KiCad 10.0.4 DRC, rules svc100_din_main_evt.kicad_dru, EVT-R2 / RD-27)

| Test | Case | A / B | Gap mm | Expected | KiCad | Result | KiCad messages (first 3) |
|---|---|---|---|---|---|---|---|
| TR_FAIL | R | AC_L / GND | 8.40 | flag by "R clearance" | flagged | OK | creepage: Creepage violation (rule 'R creepage: MAINS to every netted non-MAINS net' creepage 8.5000 mm; actual 8.4000 mm)<br>clearance: Clearance violation (rule 'R clearance: MAINS to every non-MAINS item, all layers' clearance 8.5000 mm; actual 8.4000 mm) |
| TR_PASS | R | AC_L / GND | 8.60 | clean | clean | OK |  |
| TF2_FAIL | F2 | AC_L / AC_N | 3.10 | flag by "F2" | flagged | OK | creepage: Creepage violation (rule 'F2: different MAINS nets' creepage 3.2000 mm; actual 3.1000 mm)<br>clearance: Clearance violation (rule 'F2: different MAINS nets' clearance 3.2000 mm; actual 3.1000 mm) |
| TF2_PASS | F2 | AC_L / AC_N | 3.30 | clean | clean | OK |  |
| TF1_FAIL | F1 | COM / OUT1 | 2.90 | flag by "F1" | flagged | OK | creepage: Creepage violation (rule 'F1: inside MAINS_SW' creepage 3.0000 mm; actual 2.9000 mm)<br>clearance: Clearance violation (rule 'F1: inside MAINS_SW' clearance 3.0000 mm; actual 2.9000 mm) |
| TF1_PASS | F1 | COM / OUT1 | 3.10 | clean | clean | OK |  |
| TF2x_FAIL | F2x | AC_L / COM | 3.10 | flag by "F2" | flagged | OK | creepage: Creepage violation (rule 'F2: different MAINS nets' creepage 3.2000 mm; actual 3.1000 mm)<br>clearance: Clearance violation (rule 'F2: different MAINS nets' clearance 3.2000 mm; actual 3.1000 mm) |
| TF2x_PASS | F2x | AC_L / COM | 3.30 | clean | clean | OK |  |
| TRsw_FAIL | Rsw | OUT2 / +3V3 | 8.40 | flag by "R clearance" | flagged | OK | creepage: Creepage violation (rule 'R creepage: MAINS to every netted non-MAINS net' creepage 8.5000 mm; actual 8.4000 mm)<br>clearance: Clearance violation (rule 'R clearance: MAINS to every non-MAINS item, all layers' clearance 8.5000 mm; actual 8.4000 mm) |
| TRsw_PASS | Rsw | OUT2 / +3V3 | 8.60 | clean | clean | OK |  |
| TCREEP_FAIL | R creepage (netted SELV) | AC_N / +5V | 8.40 | flag by "R creepage" | flagged | OK | creepage: Creepage violation (rule 'R creepage: MAINS to every netted non-MAINS net' creepage 8.5000 mm; actual 8.4000 mm)<br>clearance: Clearance violation (rule 'R clearance: MAINS to every non-MAINS item, all layers' clearance 8.5000 mm; actual 8.4000 mm) |
| TCREEP_PASS | R creepage (netted SELV) | AC_N / +5V | 8.60 | clean | clean | OK |  |
| TREV_FAIL | R, reversed item order | GND (first) / AC_L | 8.40 | flag by "R clearance" | flagged | OK | clearance: Clearance violation (rule 'R clearance: MAINS to every non-MAINS item, all layers' clearance 8.5000 mm; actual 8.4000 mm) |
| TREV_PASS | R, reversed item order | GND (first) / AC_L | 8.60 | clean | clean | OK |  |
| TFLOAT_FAIL | R, floating pad (no net) | COM / <no net> | 8.40 | flag by "R clearance" | flagged | OK | clearance: Clearance violation (rule 'R clearance: MAINS to every non-MAINS item, all layers' clearance 8.5000 mm; actual 8.4000 mm) |
| TFLOAT_PASS | R, floating pad (no net) | COM / <no net> | 8.60 | clean | clean | OK |  |
| TISLAND_FAIL | R, isolated copper island (no-net zone) | AC_L / <no net> zone | 8.40 | flag by "R clearance" | flagged | OK | clearance: Clearance violation (rule 'R clearance: MAINS to every non-MAINS item, all layers' clearance 8.5000 mm; actual 8.4000 mm) |
| TISLAND_PASS | R, isolated copper island (no-net zone) | AC_L / <no net> zone | 8.60 | clean | clean | OK |  |
| TZONE_F_FAIL | R, filled SELV zone F.Cu | OUT1 / GND zone | 8.40 | flag by "R clearance" | flagged | OK | creepage: Creepage violation (rule 'R creepage: MAINS to every netted non-MAINS net' creepage 8.5000 mm; actual 8.4000 mm)<br>clearance: Clearance violation (rule 'R clearance: MAINS to every non-MAINS item, all layers' clearance 8.5000 mm; actual 8.4000 mm) |
| TZONE_F_PASS | R, filled SELV zone F.Cu | OUT1 / GND zone | 8.60 | clean | clean | OK |  |
| TZONE_IN2_FAIL | R, filled SELV zone In2.Cu (inner) | OUT1 / GND zone | 8.40 | flag by "R clearance" | flagged | OK | creepage: Creepage violation (rule 'R creepage: MAINS to every netted non-MAINS net' creepage 8.5000 mm; actual 8.4000 mm)<br>clearance: Clearance violation (rule 'R clearance: MAINS to every non-MAINS item, all layers' clearance 8.5000 mm; actual 8.4000 mm) |
| TZONE_IN2_PASS | R, filled SELV zone In2.Cu (inner) | OUT1 / GND zone | 8.60 | clean | clean | OK |  |
| TR_INNER_FAIL | R, inner layer In1.Cu track | AC_L / GND | 8.40 | flag by "R clearance" | flagged | OK | creepage: Creepage violation (rule 'R creepage: MAINS to every netted non-MAINS net' creepage 8.5000 mm; actual 8.4000 mm)<br>clearance: Clearance violation (rule 'R clearance: MAINS to every non-MAINS item, all layers' clearance 8.5000 mm; actual 8.4000 mm) |
| TR_INNER_PASS | R, inner layer In1.Cu track | AC_L / GND | 8.60 | clean | clean | OK |  |
| HTEST_FAIL | MAINS to mounting hardware (hole edge) | COM / NPTH H* | 8.40 | flag by "hole" | flagged | OK | hole_clearance: Hole clearance violation (rule 'MAINS to mounting holes H*: the M3 screw shank fills the hole and is accessible metal (reinforced, 8.5 |
| HTEST_PASS | MAINS to mounting hardware (hole edge) | COM / NPTH H* | 8.60 | clean | clean | OK |  |
| J1SP_M_FAIL | J1.6 spacer to MAINS (F2) | AC_N / J1 no-net | 3.10 | flag by "J1.6" | flagged | OK | clearance: Clearance violation (rule 'J1.6 / J1.8 floating spacer pads to MAINS terminals (treated as part of the MAINS functional insulation, F2)' cl |
| J1SP_M_PASS | J1.6 spacer to MAINS (F2) | AC_N / J1 no-net | 3.30 | clean | clean | OK |  |
| J1SP_S_FAIL | J1.6 spacer to SELV (as MAINS) | J1 no-net / GND | 8.40 | flag by "J1.6" | flagged | OK | clearance: Clearance violation (rule 'J1.6 / J1.8 floating spacer pads to anything non-MAINS (reinforced, as MAINS)' clearance 8.5000 mm; actual 8.400 |
| J1SP_S_PASS | J1.6 spacer to SELV (as MAINS) | J1 no-net / GND | 8.60 | clean | clean | OK |  |
| J1SP_SP_PASS | J1.6 to J1.8 (both floating spacers) | J1 no-net / J1 no-net | 5.00 | clean | clean | OK |  |
| TISO_FAIL | SELV track inside MAINS_ISO (keep-out), and rule area itself must not create a false creepage error | AC_L / GND track | 19.50 | flag by "MAINS isolation map" | flagged | OK | items_not_allowed: Items not allowed (rule 'No SELV tracks or vias inside the MAINS isolation map') |
| TISO_PASS | SELV track inside MAINS_ISO (keep-out), and rule area itself must not create a false creepage error | AC_L / GND track | 31.50 | clean | clean | OK |  |
| TDEF_FAIL | Default 0.2 mm | +3V3 / GND | 0.10 | flag by "clearance" | flagged | OK | clearance: Clearance violation (netclass 'POWER' clearance 0.2000 mm; actual 0.1000 mm) |
| TDEF_PASS | Default 0.2 mm | +3V3 / GND | 0.30 | clean | clean | OK |  |
| TEDGE_FAIL | MAINS to board edge | AC_N / Edge.Cuts | 0.90 | flag by "edge" | flagged | OK | copper_edge_clearance: Board edge clearance violation (rule 'MAINS to board edge' clearance 1.0000 mm; actual 0.9000 mm) |
| TEDGE_PASS | MAINS to board edge | AC_N / Edge.Cuts | 1.10 | clean | clean | OK |  |

Overall: **ALL CASES MATCH** (37 cases). A FAIL case only matches when the message names the intended rule (positive control per rule). Ignored warning types: lib_footprint_issues, track_dangling, duplicate_footprints, lib_footprint_mismatch, isolated_copper, courtyards_overlap, silk_overlap, silk_over_copper. Edge violations are matched by measured value (KiCad reports them at the outline corner).
