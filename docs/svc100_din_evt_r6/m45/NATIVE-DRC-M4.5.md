# SVC-100 EVT-R6 M4.5 POWER TRIAL — native KiCad results (user's Mac)

Trial branch `hardware/svc100-din-evt-r6-m45-trial` from the M4.4 trial commit 8da79f1 (M4.4 = rollback point).
Input: SHA256SUMS all OK. Baseline in the ZIP = repo M4.4 refilled board (md5 320ba623…). Candidate (no cached fill) vs M4.4:
+21 +5V_PSU segments (0.3 mm) + 1 via 0.5/0.25 mm; nothing removed or changed (1,313 blocks kept); footprints, zones, rules
unchanged. Only the main .kicad_pcb was replaced. Native KiCad 10.0.4: refill → save (md5 89f4e787…, 63 fill polygons) → DRC (.rpt).

| Check | Result |
|---|---|
| Native DRC errors | **1 starved_thermal — D20 pad 2 [GND] B.Cu @ (127.127, 105.088) only** (same as M4.4) |
| Clearance / short / dangling / footprint errors | **0** (the 0.5/0.25 via passes the project rules: min via Ø 0.45, min annular ring 0.10 → ring 0.125 mm) |
| Isolated copper | **0** (plane_audit: 63 islands, ISOLATED 0) |
| Unconnected pads (native) | **185** (M4.4: 186). conn_check 185 / 78 nets. Per net vs M4.4: **+5V_PSU 5 → 4, no regressions** |
| Still open in this scope | +5V_PSU 4, LAN_3V3 6, PSU_OK 1, GND D20.2 |
| Copper diff | vs M4.4: only +5V_PSU (+21 tracks, +1 via) → PASS. vs M4.2: +5V_PSU, LAN_3V3, GND only → PASS |
| Mains vs R3 | **IDENTICAL 103/103**; new copper ≥12.9 mm from MAINS copper |
| Netlist / strict signal | PASS / PASS |
| Warnings | identical to M4.4 (silk_over_copper 130, silk_overlap 135, lib_footprint_mismatch 127, silk_edge 3) |

## Branch geometry
- 18.6 mm total (F.Cu 17.7, B.Cu 0.9), 21 segments, 14 of them < 0.8 mm. Width 0.3 mm. It joins existing +5V_PSU copper to
  **R6.1** (R6.2 = RLY_INH); R6.1 is the only pad touched directly → the branch carries only the R6 pull-up current, as stated.
  It must not later become a supply path for Q8.2 or other loads (keep that rule in the routing notes).
- Min clearance of the new copper to other nets 0.261 mm (GND via at 90.889, 93.289) ≥ 0.2 mm default.

## Power plane / thermal relief (after refill)
All zones still thermal relief (gap 0.4 / spoke 0.4). Area vs M4.4: GND F.Cu 2688.9 → 2676.1 mm² (−12.8, new F.Cu branch),
B.Cu 3059.2 → 3058.5, In1 4378.2 → 4377.4, In2 4327.1 → 4326.3 mm² (via antipad). +3V3 bottleneck unchanged
(L1.2→U2.2 ~2.7 mm, →U3.16 ~3.2, →C60/U17 ~1.6 mm, geometric).

## Fab note
The new via is 0.5 mm Ø / 0.25 mm drill, smaller than the 0.6/0.3 and 0.8/0.4 vias used so far. It is within the KiCad project
rules, but drill size, annular ring and any price tier must be confirmed with the PCB fab (JLCPCB 4-layer) before release (M).

## Verdict
**ACCEPTABLE as a small partial step** (−1 link, no regressions). Not a layout lock. The routing limit is reached: the remaining
+5V_PSU / LAN_3V3 / PSU_OK links need local rip-up and reroute of obstructing SELV tracks (your proposal), which changes accepted
nets → needs an explicit reviewer authorization of the region and nets, then copper_diff to show only those nets moved.
Still open: Buck C4/BST, USB M1 + D20.2, plane bottleneck, SPI quality, current/thermal, RD-68/RD-69, all safety gates.
PCB fabrication NO-GO. 230 VAC NO-GO.
