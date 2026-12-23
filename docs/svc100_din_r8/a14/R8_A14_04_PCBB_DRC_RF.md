# RD-A14-04 — PCB B DRC (16 errors) and E12 antenna keep-out

## 1. DRC errors (A13: 16 = 12 drill_out_of_range + 4 hole_clearance)
| Item | Cause | A14 change | Rule changed? |
|---|---|---|---|
| 12 × drill_out_of_range | KiCad `RF_Module:ESP32-S3-WROOM-1` has 12 EP thermal vias, drill 0.2 mm, pad 0.6 mm; board min hole 0.3 mm (2-layer standard process) | New `CNX:ESP32-S3-WROOM-1_CNX` = KiCad 10 library copy with via drill 0.3 mm (annular 0.15 mm). EP pad 3.9 × 3.9, paste, courtyard and antenna keep-out zone unchanged. Board footprint edited in place (position, nets, UUIDs kept). | No |
| 4 × hole_clearance 0.194 < 0.25 mm | USB4105 land pattern: positioning NPTH Ø0.65 to A1/B12/A12/B1 pads | GCT drawing pad sizes cannot shrink and NPTH size must not change (reviewer), so the part was changed: **HRO TYPE-C-31-M-12 (LCSC C165948, Korean Hroparts, 16P USB 2.0, 176 k–368 k stock, from $0.0975)**. KiCad land pattern NPTH-to-pad **0.397 mm**. Same pad names (A1…B12, SH), nets copied by pad name, parity 0 / 284. Other KiCad USB-C land patterns checked: Palconn UTC16-G 0.180, XKB U262 0.165 (fail); JAE DX07 0.364 (24P). | No |
| lib_footprint_mismatch (warning) | footprint differs from library | expected to clear for U1 (now matches CNX library) — confirm on re-run | — |

**Verification:** cloud parity PCB ↔ A13 netlist 0 / 284. **KiCad 10 DRC/ERC re-run on PCB B is pending** (the Mac disconnected while the run was starting). Not closed until it runs.

DFM notes: 0.3 mm vias in the EP wick solder; ask the fab for tented/plugged vias on the bottom side (JLC "via covering") or a windowed EP stencil. The HRO part's mechanical mating with the enclosure USB opening must be re-checked (body 8.94 mm wide, 7.35 mm from PCB edge per listing [VERIFY drawing]).

## 2. E12 — antenna keep-out (reviewer: try moving U1 first; check PCB A below)
Geometry (stack: PCB B J2 y 129.6 mates PCB A J8 y 152.6 → PCB B maps onto PCB A with +23 mm in y, same x):
- Antenna now at PCB B x 193.5–199.5, y 101.5–119.5 (board edge), i.e. above PCB A x 193.5–199.5, y 124.5–142.5.
- J2 (2×36 B2B, THT) runs x 104–193 at y 129.6: ~10 mm from the antenna edge at either end of the board.
- Stack gap header + socket ≈ 11 mm: PCB A copper is always inside the 15 mm Espressif clearance, wherever U1 sits on PCB B, because PCB A is larger than PCB B in every direction under PCB B.

| Option | PCB B work | Parts on PCB A inside antenna window (+2 mm) | J2 distance | Assessment |
|---|---|---|---|---|
| A — keep U1, add PCB A keep-out | none | **16**: Q3, F1, U1 (buck), U5 (OV latch), Q4, C10, C51, R146, TP32, C21, D3, C22, R2, C57, D26, C50 — buck and safety parts | ~10 mm | Moves safety-critical parts; buck switch node under antenna (RF noise) |
| B — U1 rot 0, top-right, antenna to y = 100 | move U1 only | **24** (incl. Q1 rev-pol, U4 OV comparator) | > 20 mm | Worse on PCB A |
| C — U1 rot 180, left end, antenna to x = 100.5 | move 9 PCB B parts (SW4, SW6, R3, R21, R22, C5, D3, TP4, U1) to the right end, which is free | **7** passives (C41, C16, C18, R145, R132, C11, C59) | ~10 mm (J2 pin-1 end) | Best internal-antenna option; J2 still inside 15 mm |
| D — ESP32-S3-WROOM-**1U** (u.FL) + external antenna | footprint the same family, keep-out not needed | 0 | n/a | Removes E12; also suits metal consumer units; adds antenna + cable cost and an enclosure gland |

Recommendation for review: **D for the product** (DIN consumer units are often metal), **C** if an internal PCB antenna must stay. Neither is applied in A14: C relocates parts on both boards and D changes the module and BOM, so both need reviewer/PO disposition and an RF check (not authorised). U1 has not been moved.
