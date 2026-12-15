# SVC-100 DIN — EVT Layout Review Package (RD-21 … RD-26)

Branch `hardware/svc100-din-evt-layout` (no tag). Date 2026-12-15. Schematic = R1.3c, unchanged. GPIO map unchanged. No SVC-200 / RoomBus / curtain / touch functions.
**Status in one line:** placement and MAINS routing are done and DRC-clean on real MAINS copper; SELV signal routing is **not** done (Freerouting blocked). This is a placement + insulation review package, not a routed board. Final layout approval, PCB fabrication, 230 V and production: **NO-GO**.

## RD status
| RD | Request | Status | Evidence |
|---|---|---|---|
| RD-21 | keep R1.3c schematic; A baseline, B/C alternatives; no production BOM choice | DONE | BOM-ASSEMBLY-ALTERNATIVES.md |
| RD-22 | placement optimization items 1-10 + 4-layer vs 2-layer | DONE for placement/MAINS; open items listed (DI2-DI4 distance, K2/K3 driver distance, C3 distance, Y1 distance) | PLACEMENT-ROUTING-RATIONALE.md, STACKUP-SPEC.md, `evt_place.png` |
| RD-23 | PCBA quotes + DFM; U16 and critical parts; footprint libraries + land-pattern evidence | **PARTIAL**: libraries delivered; evidence table delivered (42 footprint rows PENDING manufacturer comparison); internal DFM list; **no quotation / DFM received**; U16 procurement OPEN | FOOTPRINT-LIBRARY-EVIDENCE.md, DFM-DFT-REVIEW.md, SUPPLIER-RFQ.md |
| RD-24 | SD-2A / SD-2B split; SD-1, SD-6 open; footprint impact; rule test board | DONE (as analysis); SD-2A **OPEN** - 2 high-risk footprint items (relay coil/contact insulation, PSU OVC rating) | SAFETY-BLOCKERS-EVT.md, DRC-TESTBOARD-REPORT.md |
| RD-25 | assumptions documented; combined ICEO + leakage; timing sweep; CTR < 0.1 mA; unpowered rail; DNP contingency | DONE (model results only) | RD25-INPUT-STAGE.md |
| RD-26 | review package | delivered with the gaps marked below | this file |

## RD-26 contents
| Item | Location | State |
|---|---|---|
| Main PCB KiCad project | `hardware/kicad/svc100_din_main_evt/` | placed, MAINS routed, SELV unrouted |
| HMI PCB KiCad project (separate) | `hardware/kicad/svc100_din_hmi_evt/` | placed, unrouted |
| Netlist equivalence main+HMI vs master | `hardware/kicad/svc100_din_r1_3/check_split.py` | PASS (scripted, C) |
| Footprint libraries | `svc_din.pretty` in each project | delivered |
| Stack-up | STACKUP-SPEC.md (+ in the board file) | done |
| Placement/routing rationale | PLACEMENT-ROUTING-RATIONALE.md | done |
| Mains/SELV insulation map | INSULATION-MAP.md + .png | done |
| DRC test-board evidence | DRC-TESTBOARD-REPORT.md, `hardware/kicad/svc100_drc_testboard/` | 18/18 |
| PCB DRC report | PCB-DRC-REPORT.md, `drc_report_unrouted.txt` | 0 errors (unrouted SELV) |
| DFM/DFT review | DFM-DFT-REVIEW.md | internal only |
| Enclosure STEP + interference | `hardware/enclosure/svc100_din_evt/`, ENCLOSURE-INTERFERENCE-EVT.md | no interference; optos at the 1.0 mm limit |
| BOM + assembly alternatives | BOM-ASSEMBLY-ALTERNATIVES.md | done |
| Supplier quotations | SUPPLIER-RFQ.md | **NOT OBTAINED** |
| Safety blockers | SAFETY-BLOCKERS-EVT.md | updated |
| Release gates | docs/RELEASE_GATES.md | updated |

## Decisions requested from the reviewer
1. Accept the creepage-rule interpretation (creepage only to netted items; clearance unchanged) - INSULATION-MAP.md.
2. Approve or reject moving J6 (HMI header) to bring DI2-DI4 protection close to J3.
3. Accept body gaps RV1-K1 0.70 mm and RV1-J1 0.95 mm, or ask for relayout of the RV1 area.
4. Whether to add the DNP Schottky (GND -> +5V) footprint now (schematic delta) or only after EVT-UPR.
5. SD-2A: which product standard; and whether relay coil/contact and PSU ratings must be checked before routing continues.
6. Routing tool: user to install Java 21 on the Mac for Freerouting, or route manually.
