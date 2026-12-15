# SVC-100 DIN EVT-R2 - placement v4 (RD-28, RD-29, RD-30, RD-32)

Script `layout_scripts/place_evt.py` (v4), report `layout_scripts/placement_evt.txt`, plot `evt_place_r2.png`.
221 parts + 3 board-only holes; 79 top / 142 bottom; same-side courtyard overlaps 0 (C; KiCad's `check_courtyard_overlaps` tool does not separate sides and lists 227 top-vs-bottom pairs, all checked to be on opposite sides); closest netted SELV pad to MAINS 8.70 mm.

| Item | v3 (ca31aae) | v4 (EVT-R2) |
|---|---|---|
| J6 HMI header | above J3 (board -7, -29.7) | board (24.0, -7.0), rot 270 — chosen by `j6_search.py`: outside the DI band above J3, >= 14.8 mm from MAINS, shortest harness |
| DI1-DI4 / PULSE series R from J3 pin | 6.4-19.9 mm | 5.0-11.9 mm |
| TVS D31-D35 from J3 pin | 4.1-18.5 mm | 6.6-12.2 mm |
| Clamp D61-D65 from J3 pin | 14.9-26.9 mm | 8.5-14.6 mm |
| Relay flyback D11-D14 (centre to relay) | 3.2-16.8 mm | 3.1 mm each |
| Relay driver Q1-Q4 | 3.7-13.2 mm | 3.7-9.1 mm |
| Buck: C3 pad to U1 VIN pad | (3.5 mm centre) | 2.5 mm (cluster kept as the v3 group, moved -8.5/+13.5 mm because the relay row moved) |
| Y1 to U6 XI pad | 8.3 mm centre | 5.1 mm pad (unchanged position; WIZnet reference is tighter - routing to keep XI/XO short) |
| D39 (RD-30, DNP) | - | bottom side next to D36 |
| USB: J5 to U3 (CH340C) | 14.8 mm | **30.5 mm (worse)** - to be fixed before USB routing (RD-32: USB manual routing) |

Anchored moves (board coordinates, mm): RV1 (-0.45, -0.85 from R1.2), RV2 +1.25 x, K1-K4 -2.75 y, PS1 -2.0 y, F2 -0.8 y. TVS return paths: the TVS parts sit at the connector; their GND return goes to the In1 GND plane through a via at the TVS pad (to be enforced in manual routing).
