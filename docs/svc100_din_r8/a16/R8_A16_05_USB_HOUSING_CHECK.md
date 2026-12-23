# A16 — USB-C J1: housing opening / plug insertion check after the +0.25 mm move

**Result: cannot be closed. There is no R8 enclosure to check against, and the check exposed a placement question (MECH-USB-1).**

## 1. Enclosure status
- The R8 enclosure is not drawn yet: OI-A8-28 "Own 3D-printed DIN 43880 6M enclosure … cover openings for buttons/DIP/USB/LEDs" is open, "draw after placement refinement".
- The EVT/R5 enclosure files in `hardware/enclosure/svc100_din_evt/` belong to the earlier board family, not to R8 PCB B.
- So no opening exists yet that the 0.25 mm shift could break. The shift becomes an input to OI-A8-28.

## 2. What the board shows (PCB B, J1 HRO TYPE-C-31-M-12, top-mount horizontal, rotation 0)
- J1 is at (124.53, 118.00). The Fab body is ±4.47 × ±3.65 mm, so the body spans y 114.35…121.65.
- The SMD tails (A1…B12) are at y −4.045, the rear of the part. **The mouth faces +Y. Confirmed from the HRO drawing (§5).**
- The board outline is y 100.0…135.7. The mouth is therefore about **14 mm inside the board edge** (y 135.7), not at an edge.
- A horizontal receptacle takes the plug parallel to the PCB. A plug could reach it only along +Y over the top side of PCB B (no F.Cu courtyard in x 119–130, y 122–135.7 today). It could not come straight through a cover window above the board.
- This holds before and after the 0.25 mm move. The move put the mouth 0.25 mm closer to the edge.

## 3. Finding MECH-USB-1 (OPEN, engineering)
How the service plug reaches J1 must be decided together with OI-A8-28. Options:
- (a) Move J1 so the mouth is flush with a board edge, with a side-wall opening.
- (b) Keep J1 and provide a slot plus a plug channel along +Y. This needs a keep-out on F side x 119–130, y 121.7–135.7 and a plug-overmold envelope [VERIFY].
- (c) Use a vertical (top-entry) USB-C receptacle behind a cover window. This is a part change and needs a focused review.

Preferred direction: decide in the enclosure task, using the vendor drawing. **Do not move J1 again before that.**

## 4. Related
- The variant BOM/CPL files (`a15/variants/*`) still list J1 as GCT USB4105. The board and schematic have used HRO TYPE-C-31-M-12 since A14-04 → BOM regeneration item (already open).
- HRO drawing read 2026-12-23, see §5.

## 5. HRO drawing check (TYPE-C-31-M-12, drawing dated 2020-12-08)
Source: LCSC public datasheet https://www.lcsc.com/datasheet/C165948.pdf, viewed in the browser on 2026-12-23 (public document, no account; per updated PO rule 3).
- Body 8.94 mm wide × 7.35 mm deep. Shell opening 8.34 mm.
- The "Recommend P.C.B layout (component side)" places the signal pad row at the rear. The **PCB EDGE** line sits 5.79 mm from the top of the signal pads, on the side opposite the pads. → The mouth is opposite the SMD pad row, i.e. **+Y** in the KiCad footprint.
- In footprint coordinates the pads are centred at y −4.045 and are 1.45 mm long, so the top edge is at −4.77. The intended PCB edge is therefore at **y_local ≈ +1.02**. The body front at +3.65 overhangs that edge by about 2.6 mm (designed to protrude past the board edge).
- On PCB B (J1 at 118.00) the intended edge falls at y ≈ 119.0. The real board edge is at 135.7. **J1 sits about 16.7 mm too far inside for its intended mounting.**
- MECH-USB-1 confirmed. The preferred fix is option (a): move J1 to the +Y board edge (y ≈ 134.7 for an edge at 135.7), or to another edge that the enclosure side wall can open to. That needs a new placement, J2/B2B and courtyard checks, and a DRC run. Decide together with OI-A8-28.
