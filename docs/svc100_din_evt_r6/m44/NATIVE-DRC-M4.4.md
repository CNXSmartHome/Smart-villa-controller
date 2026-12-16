# SVC-100 EVT-R6 M4.4 THERMAL CLEANUP — native KiCad results (user's Mac)

Trial branch `hardware/svc100-din-evt-r6-m44-trial` from the M4.3 trial commit 01bd6b6 (M4.2 e6f5289 still the rollback point).
Input: SHA256SUMS all OK. The baseline in the ZIP = the repo M4.3 refilled board (md5 51a88eb6…); the bundled M4.2 = 7f4903ed… .
Candidate (no cached fill) vs M4.3: −55 +5V_PSU segments, +14 +5V_PSU segments, +1 GND segment; no via, footprint, pad-net,
zone or rule change; all 1,257 M4.2 track/via blocks byte-identical. Only the main .kicad_pcb was replaced (repo project
files kept). Native KiCad 10.0.4: refill → save (md5 320ba623…, 63 fill polygons) → DRC with full .rpt.

| # | Check | Result |
|---|---|---|
| 1 | R2.2 starved thermal | **Resolved** — not in the native report. R2.2 B.Cu now has 1 fill spoke + the 0.3 mm GND stub to via (80.59, 93.71) |
| 2 | New electrical DRC violations | **None** — clearance 0, short 0, track_dangling 0, footprint errors 0 |
| 3 | Starved thermals | **Only D20 pad 2 [GND] B.Cu @ (127.127, 105.088)** (open M1 item) |
| 4 | Isolated copper | **0** (native report has no isolated_copper; plane_audit: 63 islands, ISOLATED 0) |
| 5 | Missing connections | Native **186 unconnected pads**; conn_check 186 / 78 nets; **per-net vs M4.3: no regressions, no changes** |
| 6 | Power plane / thermal relief | All zones still thermal relief (gap 0.4, spoke 0.4). Fill area vs M4.3: F.Cu 2688.9 (=), B.Cu 3059.1 → 3059.2, In1 4378.2 (=), In2 4327.1 mm² (=). +3V3 bottleneck unchanged (L1.2→U2.2 ~2.7 mm, →U3.16 ~3.2, →C60/U17 ~1.6 mm, geometric) |
| 7 | Copper diff / mains | vs M4.3: only +5V_PSU and GND changed → PASS. vs M4.2: +5V_PSU +45 tracks +3 vias, LAN_3V3 +6 +1, GND +1 → PASS. Mains vs R3: **IDENTICAL 103/103**. Netlist and strict signal checks PASS |
Warnings identical to M4.2/M4.3: silk_over_copper 130, silk_overlap 135, lib_footprint_mismatch 127, silk_edge 3.

## Geometry notes
- New copper since M4.2 (0.5 mm power, 0.3 mm GND stub): min clearance to other nets 0.325 mm (the +5V_PSU track ↔ R2.2 GND pad);
  ≥13.79 mm from MAINS copper.
- +5V_PSU new length F 20.6 + B 21.9 mm in 45 segments; 32 of them are still < 0.8 mm (staircase left where shortcuts were
  rejected) → cosmetic cleanup before lock.
- R2.2: a 0.3 mm track to a through via is a stronger heat path than a single spoke; for a small passive pad this is normal,
  but check the two R2 pads for solder balance (tombstoning) at EVT assembly (A).

## Verdict
**ACCEPTABLE as a partial step**: R2.2 regression from M4.3 fixed, no new errors, 186 links kept, D20.2 the only DRC error.
Not a layout lock. Still open: PSU_OK, +5V_PSU (5 links), LAN_3V3 (6 links), D20.2 / M1 USB-UART corridor, buck C4/BST,
SPI quality, plane necks, current/thermal validation (+5V_PSU 0.5 mm), RD-68/RD-69 and all safety gates.
PCB fabrication NO-GO. 230 VAC NO-GO.
