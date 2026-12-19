# SVC-100 EVT-R6 — RD-133..139 status (engineering only, PARTIAL)
Date 2026-12-19. Fabrication / energization / 230 VAC: NO-GO. Not production-ready.

RD-133 DONE: W6 preserved (W6n, 9 native unconnected). V12/K1F rejected, not used.
RD-134 DONE (candidate S6): W6 copper + JLC06161H-3313 stack-up (template API 2026-12-19), thickness 1.5384 mm.
  USB L1/L2 FD (H 0.0994 Er 4.1, mask Er 3.8):
  W0.16/S0.20 bare 100.3, mask15 89.8, mask25 88.9 ohm  <- proposed rule
  W0.15/S0.20 bare 104.3, mask 93.0/92.0; W0.18/S0.20 94.3 / 84.9 / 84.1
  Mask model is pessimistic; JLC impedance-controlled order to adjust final W.
RD-135 NOT DONE: no relocation performed.
RD-136 PARTIAL: KiCad GUI interactive router (Shove) used. R123.1 (ETH_RST, gap 0.15 mm)
  cannot be closed: through-via refused (B.Cu +5V_PSU 0.8 mm trunk, power clearance 0.8 mm),
  F.Cu exit blocked by LAN_3V3. Needs RD-135 relocation of R122-R127 first.
  USB diff-pair not routed; net names USB_DP/USB_DM not recognised as a pair by KiCad
  (needs _P/_N or +/- suffix => schematic rename, owner decision).
RD-137 PARTIAL: native Cleanup Tracks & Vias (unconnected-at-one-end only) removed dangling
  stubs incl. the 5 flagged (COIL3, EN, RLY_INH x3); native DRC track_dangling 5 -> 0,
  unconnected still 9 (no connection lost). RLY_INH remains connected (unchanged unconnected set).
  3 starved_thermal (J5 shield B.Cu, J6.6 F/B; J6.6 spokes land on isolated GND island) OPEN.
  In2 +5V widen to 1.2 mm NOT done.
RD-138 FAIL: 3 electrical errors, 9 unconnected, isolated GND island present.
RD-139 PARTIAL: quotes (bare PCB) in quotes/jlcpcb_quotes_2026-12-18.json; PCBA not quoted.
