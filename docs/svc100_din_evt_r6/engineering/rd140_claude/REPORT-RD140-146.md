# SVC-100 EVT-R6 six-layer layout: RD-140 to RD-146 engineering report

Date: 2026-12-19. Branch: `hardware/svc100-din-evt-r6-c2-claude` (worktree `c2-claude`). The canonical branch, SVC-200 and RoomBus are untouched.

**Status: PARTIAL.** The RD-144 acceptance gate is **not met**: 4 unconnected items remain.

PCB fabrication, third-party design-file upload and 230 VAC energization remain **NO-GO**. This board is not production-ready.

## Result board F1

The trial project is `hardware/kicad/rd140_claude/svc100_din_main_evt.*`. It holds the PCB, the schematic with the USB rename, the project file, the custom rules (`.kicad_dru` unchanged) and the JLC06161H-3313 stack-up. The board was refilled and saved natively.

| RD-144 criterion | F1 (native KiCad 10.0.4) | Status |
|---|---|---|
| Electrical DRC errors | 0 (only 390 warnings: silk / footprint-library) | PASS |
| Unconnected items | 4: ETH_SCLK, ETH_MOSI, ETH_MISO, RTS (U3.14) | **FAIL** |
| Dangling tracks / vias | 0 | PASS |
| Isolated copper | 0 (no `isolated_copper` item) | PASS |
| Schematic netlist parity (fresh export of the renamed schematic) | 542 nodes, 0 mismatches. H1–H3 exist on the PCB only (holes, no net) | PASS |
| Insulation screen (`iso_check.py`, all six layers) | min 8.500 mm, MAINS_ISO on all layers, no SELV copper inside, NPTH 9.007 mm | PASS-SCREEN (geometric screen, not the independent review) |
| Mechanical | 22 connector / hole / PSU / fuse / relay / MOV / battery / switch footprints unchanged. Only R122 and R56 moved. 0 courtyard overlaps | PASS-SCREEN |
| MAINS and buck copper vs W6 | identical (103 / 9 objects). Zone definitions identical | PASS |
| Relay drive / inhibit / watchdog nets (20) | copper identical to S6. W6→S6 only removed dangling stubs natively | PASS |

## Work done per decision

**RD-140 (+5V_PSU under R123).**
- ETH_RST is now closed without moving +5V_PSU. A route leaves R123.1 southward on F.Cu to a new via at (127.795, 120.6), then runs on In2 to the existing ETH_RST In2 run.
- The +5V_PSU B.Cu copper under R123 is unchanged: width 0.8 mm, clearance unchanged.
- Native DRC result: 0 errors.

**RD-141 (USB).**
- Nets renamed USB_DP → USB_P and USB_DM → USB_N in the schematic (global labels only) and in the PCB. Pin groupings are identical (`evidence_usb_rename_check.txt`).
- New net class USB: 0.16 mm track, 0.20 mm diff gap.
- Main coupled pair runs on In2 from the J5 breakout to U3. P is 27.026 mm, N is 27.145 mm, so skew is 0.119 mm (≈0.8 ps).
- FD impedance on the actual 3313 stack-up:
  - L3 (In2) stripline at W0.16/S0.20: 90.0 Ω.
  - L1 microstrip at W0.16/S0.20: 89.8 Ω with 15 µm mask.
- At fabrication the order must specify impedance control of 90 Ω ±10 % on L3.
- Reference planes: In3 (+3V3) is continuous under the pair except the via antipads at U3. In1 has one 1.4 mm edge gap between J3.7 and J3.8.
- **Deviation:** the native KiCad diff-pair router was started and correctly recognised the pair (netclass USB, W0.16, G0.20). Remote selection of track ends was unreliable, so the pair was entered by exact coordinates (one centreline, parallel offset, 45° corners) and checked with native DRC. The pair is not router output.
- **Open point:** D20 (ESD) is connected through single-ended stubs: about 13 mm for N and about 20 mm for P. A site nearer J5 was searched with every signal net freed, and none was found.

**RD-142 (placement).**
- R122 (ETH_INT pull-up) moved to (136.0, 105.5, 90°) next to the ETH_INT run. This freed the lane under U18.
- R56 (CC2) moved to B.Cu (124.25, 118.5).
- Six vias were nudged ≤ 1.1 mm (listed in `rd143_power_thermal_changes.txt`).
- U18 and D20 relocation was searched; the only legal sites are their current positions.

**RD-143 (closure and power).**
- 5 of the 9 links are closed: ETH_RST, CC2, LAN_SCLK_B, LAN_MOSI_B, and the RTS Q5.2–R60.1 leg.
- In2 +5V widened to 1.2 mm over its full 37.7 mm length. The clearance screen shows no conflict.
- The 3 starved thermals (plus a 4th caused by moving R56.2) were fixed by solid zone connection on J5 shield ×4, J6.6 and R56.2. The assembler should review the soldering heat needed for these solid-connected THT pins.
- Dangling copper removed: S6 native cleanup, plus the LAN_3V3 branch that only fed the old R122.1 position.
- Relay inhibit and watchdog copper is untouched.

**RD-145 (evidence).**
- Evidence is in `evidence/`. Checkpoints: `checkpoints/W6n_baseline.kicad_pcb` and `checkpoints/S6_3313_cleanup.kicad_pcb` (S6 is also in commit 7db4692).
- Scripts are in `scripts/`.
- SHA-256 values are in `SHA256.txt`.
- Cost comparison: unchanged from the RD-139 bare-PCB quotes (`jlcpcb_quotes_2026-12-18.json`). PCBA not quoted because uploading files to a third party is NO-GO.

**Method disclosure (RD-136).**
- LAN_SCLK_B, LAN_MOSI_B, CC2, USB, the +5V widening and all moves were entered as explicit coordinates.
- ETH_RST and the RTS leg were closed by a single-connection A* path search. All other copper stayed fixed and nothing was ripped up. These traces keep 0.05 mm staircase segments.
- Freerouting was tried once, bounded, and rejected (20 open). It is not part of F1.

## Still open (`evidence/open_links_analysis.txt`)

**ETH_SCLK, ETH_MOSI, ETH_MISO** (U2 left column → U18 / R132):
- J6, a 1×10 THT header, is a six-layer wall. Its only free inter-pin gaps are on B.Cu at y 94.5, 96.5 and 100.5.
- U18 pins 2 and 5 are boxed on F.Cu by the U18 GND/PSU_OK vias and the +5V via. On B.Cu the area is blocked by the +5V B link, D20 and its stubs, and U9.
- U2 pins 7–9 have only two legal via sites.

**RTS:** every path crosses the DTR In2 run. Re-closing DTR afterwards would mean ripping relay/watchdog nets, and those are protected.

**Proposed next layout step (inside RD-146 autonomy, not yet done):**
1. Move the +5V B link (via 125.1/113.0 → 129.0/107.4) onto In2. This needs PSU_OK moved to B and the U18 GND/PSU_OK vias moved.
2. Take the three ETH lines through the free B.Cu gaps in J6 and down In2 east of J6.
3. Re-route DTR as a parallel pair with RTS.

An alternative that would need a decision: reassign the ESP32 SPI pins in the schematic. This changes schematic functionality and needs firmware changes, so it needs escalation.
