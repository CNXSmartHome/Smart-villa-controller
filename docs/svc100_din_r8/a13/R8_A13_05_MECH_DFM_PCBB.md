# RD-A13-05 — mechanical, DFM and PCB B

## PCB B (KiCad 10, rules unchanged)
- **ESP32-S3-WROOM-1 (U1) moved 0.5 mm toward the board centre.** After the A12 99 mm outline change, its body/antenna end (x = 200.0) overhung the new edge (199.5). It is now flush again, with no new overlap and pad-net parity 0 / 284.
- **RF note (OPEN):** U1's antenna end is at the board edge. The courtyard keep-out zone of KiCad's footprint extends about 15 mm beyond the module. The B2B header J2 (THT pins up to x = 192.95, y 129.6–132.1) lies about 10 mm from the module edge, inside that radius.
  - It is not under the antenna itself (antenna at x ≈ 193.5–199.5, y 101.5–119.5).
  - An Espressif layout-guideline check is needed [VERIFY]: copper/metal clearance around the antenna on all layers, including PCB A below and the B2B pins.
- **DRC: 16 errors, all pre-existing.** No new errors.
  - 12 × `drill_out_of_range`: the 0.2 mm thermal vias inside KiCad's ESP32-S3-WROOM-1 footprint, against our 0.3 mm minimum hole. KiCad also flags the footprint as modified vs the library (`lib_footprint_mismatch`).
  - 4 × `hole_clearance`: the GCT USB4105 USB-C NPTH pegs vs the 0.25 mm hole-clearance rule.
  - **Fix without relaxing rules (proposal, needs PO/CM input):**
    - (a) A CNX copy of the ESP32 footprint with the EP vias set to the CM minimum (0.3/0.6 mm). This is allowed by Espressif, which only requires the EP to be soldered to GND [VERIFY].
    - (b) USB-C: take the GCT drawing hole positions and check the CM's NPTH-to-copper capability. If the 0.25 mm rule cannot be met, use a connector whose drawing meets it.
    - Both need the CM capability sheet. Contacting the CM requires PO approval.
- Courtyards: the MCP checker reports 60 pairs, but it does not separate layers. With THT taken into account, the only real overlap is **J2 (B2B THT) under U1's keep-out courtyard**, which is the RF note above.

## Mechanical (carried from A12, unchanged)
- Board width 99 mm on both boards (reviewer accepted). The 2 mm wall is kept.
- Still OPEN: printed enclosure sample tolerance, KEFA/B2B mating drawings (PO), and B2B alignment between PCB A and PCB B. Both boards are 99 mm with the same x-origin, and the B2B pin-1 mapping is unchanged.

## DFM checklist status (pre-fab, CAD only)

| item | status |
|---|---|
| PCB A DRC with unchanged rules | **0 errors** (A13); 407 silkscreen warnings to clean before Gerbers |
| PCB B DRC | 16 errors (footprint/CM decisions above) |
| Courtyard (same side + THT) | PCB A 0; PCB B 1 (RF keep-out, OPEN) |
| Fine-pitch parts | VSSOP latches removed (ECO-PKG-1); smallest pitch is now 0.5 mm only on the ESP32/TSSOP-class parts — CM check |
| Test points | all on B.Cu, ≥ 3 mm from the logic VCC pins; accessible from below |
| Selective-solder keep-out (THT next to SMD) | OPEN (CM) |
| TBU pad 2 / stencil | [VERIFY] (A11) |
| Silkscreen | 398 overlap/over-copper warnings on PCB A → silkscreen pass before Gerbers |
