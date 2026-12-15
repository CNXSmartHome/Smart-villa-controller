# SVC-100 DIN EVT main PCB - autoroute draft v3 (Freerouting 2.1.0) - 2026-12-15

**Status: DRAFT routing, not a finished board.** Fabrication remains NO-GO.

## How it was run (reproducible)
- Java 21: Ubuntu `openjdk-21-jre-headless` 21.0.13 unpacked without root into the Cowork VM (~/jdk21); Freerouting = the user's existing `~/.kicad-mcp/freerouting.jar` (v2.1.0). The VM stops background jobs, so the route itself ran in the cloud workspace (Java 25, 2 cores), same jar and DSN.
- DSN prepared from the board (`svc100_din_main_evt_route.kicad_pcb` = board copy with MAINS_ISO set to forbid tracks/vias, so the router cannot enter the 8.5 mm reinforced zone):
  - MAINS copper (134 items) frozen as `protect`; MAINS nets not re-routed
  - outer GND pours and In2 +3V3 pour removed from the DSN (filled by KiCad afterwards); In1 GND plane limited to y >= 81 mm (SELV area)
  - signal vias 0.6/0.3 mm; POWER width 0.35 mm, FIELD 0.25 mm, default 0.2 mm
- Freerouting 14-minute job, 36 passes, optimizer off. Earlier runs v1/v2 (0.8/0.4 vias, full-board plane) stalled at 165-195 unrouted.
- SES imported into `svc100_din_main_evt.kicad_pcb`, zones refilled.

## Result (KiCad 10 DRC with the EVT rules, zones filled) - `drc_report_autorouted_v3.txt`
| Item | Result |
|---|---|
| clearance / creepage / hole / edge errors (incl. MAINS 8.5 mm reinforced rule with real SELV copper) | **0** |
| unconnected pads | **120** (GND 28, +3V3 20, +3V3A 10, +5V 9, VBUS 6, +5V_PSU 6, RLY_5V 3, ~38 signal: W5500 SPI ETH_*, IO0/EN, GATE2, COIL1/2, RLY3_CTRL, DI/PULSE, RS485_RX ...) |
| starved_thermal (error) | 32 - GND pads (U6 W5500, J5, U16 ...) with too few thermal spokes in the pours |
| isolated_copper (warning) | 140 pour islands |
| via_dangling | 3 (ETH_MOSI x2, DI2_A) |
| tracks / vias | 1338 / 106 |

## Assessment
- The autorouter alone cannot close this placement: after 36 passes 120 pads remain, mostly power nets fragmented by In2 signal tracks. The MAINS insulation is intact (0 DRC errors).
- Needed next (manual / semi-manual, then re-run DRC): (1) reserve In2 for +3V3 only (no signals) and give +5V/VBUS/+5V_PSU short wide tracks; (2) GND stitching vias + thermal-spoke fix (starved thermals); (3) hand-route the W5500 SPI/ETH pairs and ESP32 IO0/EN; (4) remove isolated copper; (5) placement items from PLACEMENT-ROUTING-RATIONALE.md (J6 move, K2/K3 drivers) would free channels.
- Previous unrouted board: git commit ca31aae.
