# SVC-100 DIN - EVT-R4b Modular LAN layout review

Branch `hardware/svc100-din-evt-r4` (from EVT-R3 e376d57). No tag. Not for fabrication. No 230 VAC.
Evidence classes: D datasheet, G native KiCad/generator, C calculation, A assumption, M measurement required. No PASS is claimed on A alone.

| # | R4 task | Result | Class | File |
|---|---|---|---|---|
| 1 | Open both candidates in native KiCad | Done. As received: 5 DRC errors each (ETH_INT/ETH_MISO short at R122/R132, mask bridge, 3 courtyard overlaps) | G | ROUTING-STATUS-R4b.md, drc_chatgpt_* |
| 2 | Native netlists vs EXPECTED-PIN-NETS.csv | R4 as received: 0 differences (PASS). R4b: only the intended J9/R121 changes + 6 new parts differ | G | EXPECTED-vs-R4b-native.txt |
| 3 | Relink schematic/PCB | Both boards updated from schematic (6 parts added, J9 footprint replaced, pad nets reassigned); split check main 199 + HMI 15 = master 214 PASS; ERC 0 | G | check_netlist_R4b.txt (154 PASS) |
| 4a | TPS22918 pin mapping | PASS (matches TI Pin Functions table) | D+G | POWER-SEQUENCING-BACKFEED-R4b.md |
| 4b | Power sequencing | Enable 3.21 V when PSU good; rail rise ~1.7-1.9 ms; turn-off ramp 4-7 ms; firmware sequence defined | C | same |
| 4c | SPI backfeed protection | R4 FAILED (direct ESP32 drive + CS pull-up to LAN_3V3). Fixed: U18 Nexperia 74LVC125APW (IOFF specified) on LAN_3V3, R121 to +3V3. TI SN74LVC125A rejected (no IOFF spec) | D+G, hardware test M | same |
| 5 | Keyed connector + adapter | Wurth 61201621621 box header, ribbon pinout with GND between signals; adapter schematic (ERC 0), chain check 12/12 PASS. Adapter PCB not drawn: module header pitch unknown | D+G / M | LAN-CONNECTOR-ADAPTER-MECHANICAL-R4b.md |
| 6 | USR-ES1 / WIZ850io mechanical | NOT demonstrated: neither fits the existing RJ45 window; USR-ES1 pinout only claimed compatible | C/A -> M | same |
| 7 | Placement + 2-layer routing | Placement 0 DRC errors. 2L autoroute incomplete (140 missing links) | G | ROUTING-STATUS-R4b.md |
| 8 | 4-layer decision | Recommend keeping 4 layers (116 missing, continuous GND plane) | C/G | same |
| 9 | ERC/DRC/mechanical/insulation | ERC 0; MAINS copper identical to R3; insulation rules unchanged; 0 clearance/creepage errors; routing incomplete | G | drc_r4b_* |
| 10 | Review package | this zip | | |

GPIO assignments: unchanged (check_netlist GPIO section PASS). No mains clearance was reduced. No SVC-200/RoomBus content.

Reviewer decisions requested:
1. Accept U18 (74LVC125A IOFF barrier), R121 move and the new J9 pinout.
2. Choose the enclosure concept for the LAN module (nose-mounted adapter with new opening, or external LAN housing).
3. Confirm 4-layer retention.
4. Authorize the SELV re-placement into the freed area before the next routing pass.
