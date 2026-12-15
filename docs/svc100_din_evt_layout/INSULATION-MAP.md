# SVC-100 DIN EVT main PCB - Mains/SELV insulation map (RD-22.6, RD-26)

![insulation map](INSULATION-MAP.png)

Source: `layout_scripts/plot_insulation_map.py` (same geometry as `write_board.py`, which writes the MAINS_ISO rule areas into the board).

| Zone / item | Nets | Rule (EVT, `svc100_din_main_evt.kicad_dru`) | Evidence |
|---|---|---|---|
| MAINS_L | AC_L, AC_LF | - | - |
| MAINS_N | AC_N | - | - |
| MAINS_SW | COM, COM_F, OUT1-4 | F1 3.0 mm inside the class | DRC test board (18/18) |
| MAINS to MAINS, different classes | L/N/SW | F2 3.2 mm clearance + creepage | DRC test board |
| MAINS to SELV (reinforced) | MAINS vs every netted non-MAINS item | **8.5 mm clearance and creepage**, all layers (8.0 design + 0.5 manufacturing); placement used 8.7 mm | DRC test board; main board DRC 0 errors (unrouted SELV) |
| MAINS_ISO keep-out | all 4 layers, area 3431 mm2 | MAINS copper + 8.5 mm; no copper pour; DRC rule forbids SELV tracks/vias inside | rule area in board file |
| MAINS to board edge | - | 1.0 mm | DRC test board |
| MAINS to enclosure screws H1-H3 | - | hole clearance 6.4 mm (screw heads treated as accessible metal) | DRC test board (re-run with H-prefixed refs) |
| J1 spacer pads 6 and 8 (no net) | - | treated as MAINS spacers: 3.2 mm to MAINS; excluded from the reinforced rule | DRC main board |
| Boundary-crossing parts | K1-K4 (coil SELV / contact MAINS), PS1 (AC in / 5 V out) | the part's own insulation rating applies (Omron G5NB, MEAN WELL IRM-10 certificates) - part of SD-2A/2B, not proven by layout | **OPEN** |

Basis of the 8.0 mm design value (A until SD-2A closes): reinforced insulation for 230 V mains, OVC III clearance 5.5 mm and PD2 / material group IIIa creepage 6.4 mm (2 x basic) per IEC 60664-1 tables, rounded up to 8.0 mm for EVT. The 8.01 mm R1.3c figure is replaced by an 8.5 mm layout rule because RD-22.7 states that 8.01 mm is not enough margin.

## Creepage rule fix made in this package (DRC)
The first DRC runs reported 17 creepage errors. All were false paths to **no-net** items, not to SELV copper:
- J1 no-net spacer pads (3.38 mm, 5.7 mm, 6.47 mm, 8.46 mm),
- the B.Cu ENCL_BOTTOM_SUPPORTS rule area (0.4 mm, 1.13 mm, 5.98 mm),
- the MAINS_ISO rule area itself (8.45 mm, 8.50 mm).
KiCad 10's creepage check treats rule-area outlines and unconnected pads as conductors. The reinforced rule was split: clearance keeps the full scope; creepage applies only to items with a net (`B.NetName != ''`). After the change the main board has 0 errors and the test board still flags all 8 reinforced FAIL cases with 8.40 mm (18/18 match), so the change did not hide a real violation. Reviewer to confirm this rule interpretation.
