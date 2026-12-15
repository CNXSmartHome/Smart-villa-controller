# EVT-R6 — Milestone M2 (buck loop / +5V / GND taps) — tool-assisted, verified

Flow (RD-58 amendment, approved): KiCadRoutingTools v0.24.18 on a routing COPY whose MAINS_ISO
rule area was set to tracks/vias not_allowed (the tool does not honour the 8.5 mm R rule).
Only new SELV copper was transplanted (by uuid, `layout_scripts/transplant.py`) into the real board;
zones/rules of the real board untouched. Verification is by native KiCad DRC, not tool output.

Steps
1. route_planes (GND In1 / +3V3 In2) — used only to place the U2 EP thermal via array (9 × GND, 0.6/0.3).
   Its zone-setting changes were NOT transplanted.
2. route.py nets SW BST BUCK_EN +5V, F/B only, power widths +5V 0.8 / SW 0.6, escalation off,
   same-net-pad-clearance 0.1 (no new via-in-pad).
3. GND tap stubs + vias (`layout_scripts/gnd_taps.py`) at pads whose thermal spokes were cut
   (identified from KiCad's own fill with `layout_scripts/spokes.py`): C10.2 C62.2 U1.4 U11.3 U3.1 U18.1
   C8.2 D33.2 U2.15 D34.2 C32.2 C7.2 D31.2 D3.2 U12.3 D36.2 U16.1 U4.5 J5.A1/B12 J5.A12/B1 R127.2 C30.2;
   C3.2 tied to the U1.4 tap via with an F.Cu stub.

Results (evidence D = measured on the file)
- KiCad 10 DRC (refilled): 0 errors; warnings silk/lib/isolated_copper only (D)
- mains_identity vs R3: IDENTICAL 103/103 (D)
- conn_check: SW, BST, BUCK_EN, +5V, GND complete; board total missing 401 -> 274 (D)
- new vias in SMD pads: none except intended U2.39 EP thermal array (needs plugged/tented via note) (D)
- widths: SW 0.6, BST/BUCK_EN 0.3, +5V 0.8 except 2.3 mm of 0.3 mm pad-escape necks near (123.3..124.7, 112.2..113.2) and (88.7, 105.3..105.8) — OPEN for reviewer (D)
- +3V3 (In2 plane) pads not yet tapped: 37 missing links — next milestone (D)

M1 USB (RD-56) status: NOT routed. route_diff could not produce a coupled pair
(J5 A6/B6 interleave + D20 flow-through + U3); single-ended fallback gave a 4.6 mm mismatch
and is NOT accepted. Manual routing required. No completion is claimed.
