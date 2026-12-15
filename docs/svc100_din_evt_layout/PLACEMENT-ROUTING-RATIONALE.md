# SVC-100 DIN EVT main PCB - placement and routing rationale (RD-22)

Board 100 x 85 mm (unchanged), 4 layers, 220 footprints (main project), 81 top / 139 bottom. Schematic = R1.3c, GPIO map unchanged, no new functions.
Scripts (all in `hardware/kicad/svc100_din_main_evt/layout_scripts/`): `place_evt.py` (placement v3), `route_mains_final.py` (MAINS copper), `write_board.py` (writes the board), `check_pos.py`, `plot_evt.py` (placement plot `evt_place.png`), `plot_insulation_map.py`.

## RD-22 items

| # | Item | What was done | Result (class) | Remaining |
|---|---|---|---|---|
| 1 | RV1-K1 and J4-J5 courtyard overlaps | RV1 moved 1.0 mm left / 0.25 mm down; J5 0.6 mm left; RV2-RV5 1.25 mm down (RV3 also 1.0 mm left) to open a MAINS routing channel | 0 same-side courtyard overlaps (C, `check_courtyard_overlaps`); RV1 body to K1 body 0.70 mm, RV1 to J1 0.95 mm (M, enclosure CAD) | reviewer to accept the small body gaps |
| 2 | DI/pulse protection near the connector | groups seeded at J3; first-stage parts (series R, TVS/clamp) closest | DI1 R73 6.7 / D31 4.1 mm, PULSE R114 6.4 / D35 13.7 mm; **DI2-DI4 series R 18-20 mm, clamps 10-18.5 mm from J3** (C) | area above J3 is occupied by J6 (HMI header), U2, U4. Proposal (needs reviewer OK, not done): move J6 to free 8 x 12 mm above J3 |
| 3 | AP63203 loops and decoupling | U1, L1, C3-C7 forced to the top side; input cap C3 3.5 mm, C4 5.7 mm, L1 5.4 mm (centre-centre) | C | hot loop (VIN cap - U1 VIN/GND) to be closed on F.Cu with In1 GND directly below during routing; C3 should move to <= 2 mm when routed |
| 4 | W5500 reference layout | decaps C40-C43 on B.Cu under the LQFP (0.9-7.0 mm), Y1 8.3 mm, J4 15 mm; In1 GND solid under the PHY area | C | 25 MHz crystal at 8.3 mm is longer than the WIZnet reference (~5 mm); TX/RX pairs to J4 to be routed as 100 ohm pairs (no impedance control ordered) |
| 5 | Relay driver and flyback loops | Q1-Q4 / D11-D14 grouped per relay | K1 3.7/3.2, K2 3.7/**16.8**, K3 **13.2/12.4**, K4 7.8/7.5 mm (C) | D12, Q3, D13 too far: re-placement of the K2/K3 drivers is the first item of the next placement iteration |
| 6 | Mains isolation zones, all-layer keep-outs | MAINS_ISO rule area on all 4 layers (MAINS copper + 8.5 mm, no pour) + DRC rule against SELV tracks/vias inside | C, DRC test board | - |
| 7 | 8.01 mm not sufficient | reinforced layout rule 8.5 mm; placement used 8.7 mm (closest netted SELV pad to MAINS 8.70 mm, TP3 +5V_PSU) | C | final value depends on SD-2A |
| 8 | Bottom clearance vs enclosure | B.Cu footprints forbidden over support ribs (ENCL_BOTTOM_SUPPORTS) and screw bosses (r 4.9 mm); height check of all 139 bottom parts | worst air gap 1.00 mm (5 optos, LTV-817S at 4.0 mm assumed max), BT1 1.62 mm (M) | see ENCLOSURE-INTERFERENCE-EVT.md |
| 9 | Separate Main and HMI projects | `svc100_din_main_evt` (sheets 01-05, 220 fp) and `svc100_din_hmi_evt` (sheet 06, 15 fp); `check_split.py` proves netlist equivalence with the master | PASS of the equivalence check (C, scripted) | - |
| 10 | Test-point fixture access | all 30 TPs on B.Cu, >= 8 mm from the board edge, min pitch 3.17 mm, none in MAINS_ISO | C | fixture pockets needed for bottom parts up to 4 mm |

## Mains routing (done)
All 9 MAINS nets routed by `route_mains_final.py`: grid router 0.25 mm, 4 layers, exact distance maps (SELV >= 8.7 mm + half width, other MAINS classes >= 3.3 mm, edge 1.1 mm, screws 8.1 mm). Track 1.0 mm (COM is fused by F2 T3.15A and the relays switch contactor coils only), vias 1.2/0.6 mm. Layer use (track chains): F.Cu 17, B.Cu 4, In1.Cu 1, In2.Cu 1; 1 via. Result: `mains_route_report.json` (all nets connected).

## Signal routing (NOT done) - blocker
The SELV signal, power and GND routing (436 unconnected pads) needs an autorouter run plus manual clean-up. Freerouting cannot run: the Mac has no Java runtime (`check_freerouting`: java not found), and downloading Freerouting into the cloud workspace was blocked by the session's safety policy. Options for the user: install a Java 21 runtime on the Mac (then `kicad__autoroute` can run locally), or route manually in KiCad. Until then this package is a **placement + MAINS routing** review package, not a routed board.

## HMI PCB
87 x 24 mm, 2 layers: LEDs D40-D45 and series resistors R140-R145 on the light-pipe positions of the R1.2 cover (x = -36/-24/-6/2/10/18 mm), SW2 at the button (x = 31), J7 on B.Cu at the harness position, 4 x M2 holes, B.Cu H_GND pour. 0 courtyard overlaps, DRC 0 errors (warnings only). Not routed (small; manual).
