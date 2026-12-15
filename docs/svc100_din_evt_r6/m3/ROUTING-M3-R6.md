# SVC-100 DIN EVT-R6 — M3 (+3V3 on In2) + RD-68 follow-up — review evidence

Baseline 872263c · branch hardware/svc100-din-evt-r6 · no tag · PCB fab NO-GO · 230 VAC NO-GO
Evidence tags: D = measured from the board file / native KiCad output; A = assumption; R = reviewer action.

## What changed
1. **+3V3 plane taps (M3):** 40 +3V3 through vias (0.6/0.3) with stubs of 0.4 mm or 0.3 mm from every +3V3 SMD pad
   that was not on In2 (37 islands). Source L1.2 got 3 vias, ESP32 U2.2 2, C5.1 2, the others 1 each
   (`layout_scripts/plane_taps.py`: every via ≥0.25 mm from other-net copper (FIELD 0.32 mm), not in or touching any
   SMD pad, ≥0.25 mm from holes, outside MAINS_ISO).
2. **U4.8 (RS485 3V3):** there was no room for a via. KiCadRoutingTools routed U4.8 to the U1.1 tap via on the
   temporary board (MAINS_ISO hard keepout, all layers). The router also **re-routed the M2 BUCK_EN net**
   (part of it now runs on B.Cu under U4 with 2 vias, 0.8/0.4). BUCK_EN and +3V3 were imported as whole nets
   (`layout_scripts/netsync.py`); nothing else was imported. → **R: BUCK_EN geometry has changed since the M2 review.**
3. **RD-68:** +5V pad-exit necks widened: 0.3 → 0.6 mm (3 segments at (123.3–124.74, 112.2–113.2)) and
   0.3 → 0.8 mm (2 segments). Every segment keeps ≥0.3 mm to other-net copper (D). No 0.3 mm +5V segment
   remains (D).
4. **Thermal repairs:** GND tap via for U11.3, and a B.Cu GND stub C31.2 → C30.2. The BUCK_EN re-route had cut
   the thermal spokes of both pads.
5. Canonical zones, custom rules (.kicad_dru) and MAINS copper are unchanged. No whole-board autorouting.

## Results
| Check | Result | Evidence |
|---|---|---|
| Native KiCad 10 DRC after refill — **errors** | **0** | drc_m3.json (D) |
| DRC warnings | 414: isolated_copper 21 (M2: 17), silk_overlap 135, silk_over_copper 128, lib_footprint_mismatch 127, silk_edge 3 | drc_m3.json (D) |
| **Unconnected items** (independent conn_check; the KiCad DRC call does not report them) | **237 missing links in 95 nets** (M2: 274) — matches the RD-71 target | connectivity_m3.txt, REMAINING-LINKS-M3.csv (D) |
| +3V3 / GND / +5V / SW / BST / BUCK_EN | complete (0 missing) | (D) |
| Mains identity vs R3 | IDENTICAL 103/103 | mains_identity_m3.txt (D) |
| New via-in-pad | none (only the conditionally accepted U2.39 EP thermal array from RD-69) | (D) |

## Power-plane audit (from KiCad's own fill) — plane_audit_m3.txt
- In2 +3V3: 1 island, 4467 mm², 40 +3V3 vias, 139 foreign antipads (D).
- In1 GND: 1 island, 4465 mm²; F.Cu GND 4 islands and B.Cu GND 1, every island touches same-net copper (D).
- Narrowest plane neck from source L1.2 (local via spokes excluded): ESP32 U2.2 ≈ 5.2 mm, CH340C ≈ 6.2 mm,
  LAN/U17 area ≈ 4.3 mm (D). Rough estimate (A): ESP32 Wi-Fi TX peak ~0.5 A plus W5500 ~0.15 A on an
  18 µm inner plane with a ≥4 mm neck → a few mV of DC drop. **This is not a transient/PDN qualification.**
- Pad-to-via distances: PLANE-TAP-DISTANCES-M3.csv. Above 2 mm: U2.2 2.62 mm (2 vias), U4.8 3.38 mm (track),
  U1.1 2.31, R63.1 2.05, R62.1 3.61 (pull-up), J6.1 4.01 (TH connector, plane-connected) (D).
  → **R: the ESP32 3V3 pin's via distance and its decoupling path need review.** Moving the decoupling cap /
  via closer to U2.2 is recommended in M4.

## OPEN / for reviewer
- isolated_copper rose 17 → 21. KiCad reports no coordinates for these. The independent audit finds no
  dangling island. Needs checking in the KiCad GUI. Not suppressed.
- Independent review of the M2 buck loop (SW area, BST, input capacitor return, GND stub repairs) and of the
  BUCK_EN re-route: not done by the author (RD-72).
- RD-68: current per segment, minimum manufactured cross-section and temperature rise: not verified (no thermal
  qualification).
- RD-69: U2 land pattern / PCBA via-treatment / stencil — fabrication and assembly notes not yet updated.
- RD-70 M1 USB: OPEN, not started this round.

## Screenshots
m2_buck_top.png, m2_buck_bottom.png, m3_esp32_top.png, m2_5v_necks_top.png, m3_plane_in1.png, m3_plane_in2.png
