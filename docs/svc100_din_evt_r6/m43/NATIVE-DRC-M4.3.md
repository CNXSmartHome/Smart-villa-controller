# SVC-100 EVT-R6 M4.3 POWER TRIAL — native KiCad results (user's Mac)

Trial branch `hardware/svc100-din-evt-r6-m43-trial` from the M4.2 trial commit e6f5289 (M4.2 kept as the rollback point).
Input: SHA256SUMS all OK. The baseline in the ZIP = the repo's M4.2 refilled board (md5 7f4903ed…). The candidate has 0 cached
fills. The repo .kicad_pro/.kicad_dru/schematic were kept; only the main .kicad_pcb was replaced.
Native KiCad 10.0.4: refill all zones → save (md5 51a88eb6…, 63 fill polygons) → DRC with full .rpt.

## Native DRC (drc_m43_report.rpt)
| | M4.2 | M4.3 |
|---|---|---|
| Errors | 1 starved_thermal (D20.2) | **2 starved_thermal** |
| — D20 pad 2 [GND] B.Cu @ (127.127, 105.088) | open (M1) | open (M1) |
| — **R2 pad 2 [GND] B.Cu @ (79.825, 95.150), actual 1 spoke** | — | **NEW (regression)** |
| Clearance / short / track_dangling / footprint errors | 0 | 0 |
| Unconnected pads (native) | 194 | **186** (−8) |
| Warnings | silk_over_copper 130, silk_overlap 135, lib_footprint_mismatch 127, silk_edge 3 | identical |
Cause of R2.2: the new +5V_PSU B.Cu track runs 0.41–0.64 mm below the pad (11 new segments and the new via at (78.6, 95.7)
within 0.9 mm) and cuts the GND_BCu thermal spokes. The pad keeps one spoke and stays connected (GND has no new missing link).
Possible fix (checked against geometry only, NOT applied): a 0.3 mm B.Cu GND stub R2.2 → existing GND via (80.59, 93.71),
1.63 mm long, ≥0.2 mm from other copper. Needs native DRC after it is applied.

## Connectivity (independent conn_check / plane_audit v2 on the filled board = native count)
186 links in 78 nets. +5V_PSU 11 → 5 (open groups: C1.1/D1.2 | C11.1/R5.1 | Q8.2 | U9.3 …), LAN_3V3 8 → 6.
GND still has one open link (D20.2). EN / LAN_RST / ETH_MISO strict audit PASS. Netlist check PASS.

## Copper diff and mains (vs M4.2)
+5V_PSU +86 tracks +3 vias (0.8/0.4); LAN_3V3 +6 tracks +1 via; nothing removed or changed; footprints, pad nets, zones and
rules unchanged → PASS. Mains identity vs R3: IDENTICAL 103/103. New copper ≥13.79 mm from MAINS copper and ≥4.96 mm
outside the MAINS_ISO area (0 items inside it). Native DRC with the custom rules (8.5 mm R) reports no clearance error.

## Power-plane audit (after refill)
Islands 63, ISOLATED 0. Fill area vs M4.2: GND F.Cu 2711.7 → 2688.9 mm², B.Cu 3081.5 → 3059.1, In1 4383.5 → 4378.2,
In2 +3V3 4332.4 → 4327.1 mm² (new via antipads and tracks). +3V3 bottleneck (geometric) unchanged: L1.2→U2.2 ~2.7 mm,
→U3.16 ~3.2, →C60/U17 ~1.6 mm.

## Track quality (for review)
All new tracks 0.5 mm. +5V_PSU new length F 20.6 mm + B 22.0 mm; LAN_3V3 F 2.7 + B 4.1 mm. 80 of the 92 new segments are
shorter than 0.8 mm (grid staircase on diagonals) → merge into straight 45° segments before lock. Current capacity of 0.5 mm
for the +5V_PSU load is not verified (RD-68-type review needed).

## Verdict
**Do not accept M4.3 as-is**: −8 unconnected but +1 new DRC error (R2.2 starved thermal). Keep M4.2 as the baseline.
Re-submit with the R2.2 thermal fixed (e.g. the stub above) and the staircase segments cleaned, then re-run native DRC.
PCB fabrication NO-GO. 230 VAC NO-GO.
