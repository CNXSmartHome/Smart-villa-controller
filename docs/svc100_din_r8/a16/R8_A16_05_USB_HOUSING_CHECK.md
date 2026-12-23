# A16 — USB-C J1: housing opening / plug insertion check after the +0.25 mm move

**Result: cannot be closed. There is no R8 enclosure to check against, and the check exposed a placement question (MECH-USB-1).**

## 1. Enclosure status
- The R8 enclosure is not drawn yet: OI-A8-28 "Own 3D-printed DIN 43880 6M enclosure … cover openings for buttons/DIP/USB/LEDs" is open, "draw after placement refinement".
- The EVT/R5 enclosure files in `hardware/enclosure/svc100_din_evt/` belong to the earlier board family, not to R8 PCB B.
- So no opening exists yet that the 0.25 mm shift could break. The shift becomes an input to OI-A8-28.

## 2. What the board shows (PCB B, J1 HRO TYPE-C-31-M-12, top-mount horizontal, rotation 0)
- J1 is at (124.53, 118.00). The Fab body is ±4.47 × ±3.65 mm, so the body spans y 114.35…121.65.
- The SMD tails (A1…B12) are at y −4.045, the rear of the part. **Reading the footprint, the mouth faces +Y [VERIFY against the HRO drawing].**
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
- The HRO drawing is needed (body width 8.94 mm, protrusion 7.35 mm from the listing [VERIFY]). Per PO rule 3, nothing is requested from the vendor; the PO supplies a downloaded drawing/STEP if needed.
