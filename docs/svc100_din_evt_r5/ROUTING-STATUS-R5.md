# EVT-R5 RD-53/54 - main PCB placement and routing status

Baseline verified: 6214429 = EVT-R4b placement, 202 footprints, 99 MAINS segments + 4 vias, no SELV copper; LAN group at the R4b positions (G). The commit also carries 2 KiCad autosave backups of the then 2-layer project (now archived), harmless.

## Placement (committed 0b3f6bc)
- anneal_place.py (simulated annealing, rotations/sides unchanged). Fixed: MAINS parts and everything touching MAINS_ISO, connectors, relays, ESP32, buck loop (U1, L1, C3-C7), LAN group J9/U17/U18 + passives.
- Weighted HPWL (USB, SW, BST x6) 3355 -> 3214 (-4 %), density penalty 112.7 -> 106.5. 99 SELV parts moved.
- Native KiCad placement DRC: **0 errors** (silk/library warnings only).
- Deviation from RD-53: U3 CH340C could not be brought next to J5 (no legal space without moving the USB power path / LAN group); D+/D- run ~28 mm (USB FS, acceptable electrically, reviewer to accept or re-place manually).

## Routing (critical-first, autorouter; NOT manual)
| Stage | Nets | Result |
|---|---|---|
| A (12 min) | 58 critical nets: buck SW/BST/EN, USB, UART, SPI/LAN, PSU_SENSE/OK, relay gates/coils/inhibit/ARM, EN/IO0/DTR/RTS, RS485 | 9 connections unrouted |
| B (25 min, A protected) | all 110 | last pass 155, best pass 114 unrouted (Freerouting) |
| After import + zone fill (conn_check.py) | | **125 missing pad links in 63 nets** (19 GND via drops); 17 starved thermals; 89 isolated islands |

MAINS copper of the draft: identical to EVT-R3 (mains_identity.py); 0 clearance/creepage errors.
The draft is kept as route/r5_stageB_draft.kicad_pcb; the board file stays at the clean placement (0b3f6bc) so manual routing starts from clean copper.

## Conclusion
RD-54 (0 missing links, no starved thermals/dangling/unintended islands) is NOT met. Three autorouter attempts on 4 layers plateau at 87-160 missing connections. The remaining work is genuine interactive routing (KiCad push-and-shove) of the critical circuits and fan-out around the ESP32. A batch autorouter cannot close it. No safety clearance was reduced to try.
