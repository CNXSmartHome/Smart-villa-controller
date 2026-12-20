# RD-152G — Footprint review (EVT-R7, engineering only)

Checkpoint board: `hardware/kicad/rd140_claude/svc100_din_main_evt.kicad_pcb` (SHA-256 `3d24557d…ea72ec`). Design baseline: `f8b7aa4`.

## 1. R56.2 solid zone connection — intentional deviation
- R56 sits on B.Cu (0603, CC2/GND). Pad 2 (GND) has `zone_connect 2`, which is a solid connection. Pad 1 (CC2) uses the default thermal relief.
- **Recorded as an intentional deviation from RD-143.** It was kept as it is, as instructed. It fixed the starved-thermal finding. Assembly review should check soldering and rework of this pad (EVT checklist, USB/assembly item).

## 2. C62 (LAN_CT timing capacitor, 1 nF, 0603)
- **No MPN.** The schematic field is `MPN = TBD CT capacitor`, so there is no datasheet land pattern to check against. **ESCALATION:** choosing the part changes component specifications (RD-146), so the engineering owner must decide.
  - Requirement from the circuit: 1 nF, ≥ 6.3 V (the CT pin of load switch U17 is low voltage), C0G/NP0 or X7R, 0603.
  - If no MPN is chosen, the land pattern used is the generic 0603 IPC-7351 nominal pattern from the project library `svc_din:C_0603_1608Metric`: pads 0.90 × 0.95 mm at ±0.775 mm (pitch 1.55 mm). For a 1.6 × 0.8 mm body this is the usual land pattern recommended by most 0603 MLCC makers.
- **Finding.** On the board, C62's pads were stored with angle 0 while the footprint is at 90°. The pads were therefore turned 90° relative to the library: 0.95 mm along the body axis and 0.90 mm across it. This is the "board pad 0.95 × 0.90 vs library 0.90 × 0.95" difference. No other footprint on the board had this.
- **Fix.** Pad angle set to 90 for pads 1 and 2. Pad centres (±0.775 mm), pad numbers and nets (1 = LAN_CT, 2 = GND) are unchanged. Copper, mask and paste now match the library.
- **Checks after the fix (native KiCad 10.0.4, after refill):**
  - 0 errors, 0 unconnected.
  - The lib_footprint_mismatch warning for C62 is gone (127 → 126). All other warnings are identical to `f8b7aa4` (`G1_drcwarn_vs_f8b7aa4.txt`).
  - Script clearance check: 0 violations.

## 3. Bottom-side (B.Cu) footprints — orientation, pin 1, polarity
- **No B.Cu footprint is rotated 180°.**
  - The board has 123 footprints on B.Cu: 82 at 0° and 41 at 90°.
  - In 92 of them, the pad X coordinates in the file are mirrored (x → −x). That is how KiCad stores a footprint flipped to the bottom side; the "91 footprints rotated 180°" in the request is probably this group. The other 31 have pads symmetric about the Y axis, so the mirroring does not show.
- **Pads** (`G1_fpaudit.txt`): every pad of every B.Cu footprint matches the library pad after mirroring. Number, size, shape and angle all match, with no other differences.
- **Graphics** (`fp_bcu_graphics.txt`): silk, fab and courtyard graphics, including the pin-1 and polarity marks, match the mirrored library footprint for all 123 B.Cu footprints. Only the start/end order of arcs differs, which is the same shape. The pin-1 and polarity marks therefore stay in the same place relative to the pads as in the library.
- **Library correctness** (whether each library footprint's own pin-1 mark is right for its datasheet) was not re-checked in this step.
- "Update All Footprints from Library" was **not** used.
- Front-side differences from the library that are deliberate local edits:
  - F1 and F2 have extra fuse outline, courtyard and fab graphics.
  - H1–H3 have an enlarged courtyard for the screw head, and the Cmts.User circle was removed.

## 4. CPL (internal check only — not sent anywhere)
- `R7-G1-cpl-internal.csv` was exported with kicad-cli (mm, both sides). It has 169 parts; H1–H3 and TP1–TP30 are excluded as virtual or not placed.
- Results from `cpl_check_G1.txt`:
  - X/Y equal the footprint origins.
  - Side equals the footprint layer.
  - Rotation equals the board angle for every row: **0 mismatches**.
- Origin vs centre of the pad bounding box:
  - THT connectors, relays and PS1 are referenced to pin 1, as expected.
  - SMD parts with an offset: **J5 USB-C 3.68 mm** and **U2 ESP32 module 0.62 mm**. The assembler must check these placement offsets.
  - Bottom-side rotations are KiCad's own convention. An assembler such as JLCPCB applies its own bottom-side rotation and mirror rules, which must be checked in their viewer before any order. Ordering is NO-GO.
