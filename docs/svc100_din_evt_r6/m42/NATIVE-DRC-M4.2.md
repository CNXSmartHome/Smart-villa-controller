# SVC-100 EVT-R6 M4.2 THERMAL TRIAL — native KiCad results (user's Mac)

Trial branch `hardware/svc100-din-evt-r6-m42-trial` from the M4.1 trial commit 0d1c6d8 (M4.1 and M4 branches untouched).
Input check: SHA256SUMS all OK. The baseline in the ZIP = the M4.1 filled board in the repo (md5 facba282…). Board diff vs
baseline: exactly 4 added F.Cu GND segments (0.25 mm); no track/via removed or changed; footprints, zone settings and
rules unchanged. Only the main .kicad_pcb was replaced (repo .kicad_pro/.kicad_dru/schematic kept).
Native KiCad 10.0.4: refill all zones → save (md5 7f4903ed…, 62 fill polygons) → DRC with a full text report.

## 1–2. Starved thermals and actual marker locations (native .rpt; item coordinates are real)
| Marker | M4.1 (reference re-run, drc_m41_reference_report.rpt) | M4.2 (drc_m42_report.rpt) |
|---|---|---|
| J3 PTH pad 7 [GND] F.Cu @ (110.750, 120.000) — "1 spoke to isolated island" | error | **cleared** |
| J9 PTH pad 8 [GND] F.Cu @ (143.540, 100.620) — actual 1 | error | **cleared** |
| J9 PTH pad 10 [GND] F.Cu @ (143.540, 103.160) — actual 1 | error | **cleared** |
| D20 pad 2 [GND] B.Cu @ (127.127, 105.088) — actual 1 | error | **still open** (left for M1 relocation, as intended) |
DRC errors 4 → 1. (The JSON from the MCP still reports the zone corner (149.5, 40.5); the .rpt lists both items, the second being the pad.)

## 3. Through-hole solderability / thermal relief
All four zones keep thermal-relief pad connection (gap 0.4 mm, spoke 0.4 mm); no zone was changed to solid.
The added 0.25 mm segments are narrower than a 0.4 mm spoke. Copper contacts per layer after the trial:
J3.7 F 2 fill + 2 tracks, In1 3, B 2; J9.8 F 1 + 1 track, In1 3, B 3; J9.10 F 1 + 1 track, In1 3, B 2
(approximate count from the saved fill; In2 has no connection, as intended). No layer exceeds 4 connections → the pads
remain thermally relieved, comparable to a standard 4-spoke pattern. Physical solder-fill confirmation on the EVT build is
still required (A), especially J9 (IDC header) and J3 (terminal block).

## 4. Missing pad links
Native ratsnest: **194 unconnected pads** (M4.1 also 194). Independent conn_check / plane_audit: 194 links in 78 nets —
no change. Open in M4 scope: PSU_OK, CH_TX, CH_RX, U0RXD, U0TXD (M1 corridor), GND D20.2.

## 5. Copper diff and mains identity
copper_diff M4.1 → M4.2 (geometry, fills ignored): GND +4 tracks only; footprints, pad nets, zones and rules unchanged → PASS.
Mains identity vs R3: IDENTICAL 103/103. Netlist check: PASS. strict_signal_audit: PASS.

## 6. Power-plane audit (plane_audit v2, filled board)
Fill islands 62, ISOLATED 0. GND F.Cu 2711.7 mm², B.Cu 3081.5, In1 4383.5, In2 +3V3 4332.4 mm² — identical to M4.1.
+3V3 bottleneck (geometric): L1.2→U2.2 ~2.7 mm, →U3.16 ~3.2, →C60/U17 ~1.6 mm — unchanged (still OPEN from M4).

## 7. Clearance
Native DRC: 0 clearance, 0 short, 0 track_dangling. Nearest other-net copper to the new segments: 0.327 mm (LAN_MOSI, J9.8),
0.341 mm (LAN_MOSI, J9.10), 0.595 mm (ETH_SCLK, J3.7), 0.673 mm (ETH_MISO, J3.7) ≥ 0.2 mm default / 0.3 mm FIELD.
Warnings unchanged vs M4.1: silk_over_copper 130, silk_overlap 135, lib_footprint_mismatch 127, silk_edge 3.

## Verdict
No regression found. **Trial ACCEPTABLE as a partial step** (3 of 4 thermal errors closed). Not a layout lock: D20.2,
PSU_OK, the M1 USB/UART corridor, the buck C4 item, SPI reference/length and plane necks remain OPEN.
PCB fabrication NO-GO. 230 VAC NO-GO.
