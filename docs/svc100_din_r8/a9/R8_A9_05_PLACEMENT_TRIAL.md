# RD-A9-05 — Preliminary placement trial (parallel, trial copies only)

Baseline 2217b3e. The baseline boards `svc_pwr.kicad_pcb` / `svc_cpu.kicad_pcb` are **unchanged**. The trial is in `hardware/kicad/r8_claude/trials/a9_place/`. Moves were made with KiCad 10 (MCP) on the Mac. **Nothing is locked; no routing; DRC rules unchanged.**

## 1. RS-485 line protection near the field connectors (trial)

Finding: on PCB A the B2B socket J8 courtyard (y 150.8–156.9) runs along almost the whole terminal row (J4–J7 start at y 159.2). That leaves about 2.3 mm on the top side between them — too little for any SMA TVS. The only short path is the **bottom side between the two pin rows of each two-level terminal** (free y ≈ 162.3–172.1, 9.8 mm).

| Part | Function | A8 position (distance to its terminal pin) | Trial (B.Cu) | Distance |
|---|---|---|---|---|
| D28 / D29 | RB TVS A / B | 31.5 / 15.2 mm | under J5 (170, 164.4 / 168.4) | 6.2 / 11.7 mm |
| F3 / F4 | FA series A / B (TBD) | 44.0 / 45.0 mm | under J6 (158.4, 164.4 / 168.4) | 10.4 / 9.6 mm |
| D30 / D31 | FA TVS A / B | 44.2 / 33.6 mm | under J6 (151, 164.4 / 168.4) | 4.3 / 7.7 mm |
| F6 / F7 | FB series A / B (TBD) | 56.0 / 53.0 mm | under J7 (139.6, 164.4 / 168.4) | 10.4 / 9.6 mm |
| D33 / D34 | FB TVS A / B | 63.3 / 52.8 mm | under J7 (132.2, 164.4 / 168.4) | 4.3 / 7.7 mm |

Checks on the trial board (rules unchanged):
- DRC: 431 → 431 (25 clearance errors, all pre-existing, **0 involving moved parts**; 0 courtyard overlaps).
- Pad-net parity against the KiCad 10 netlist: 1102 pads, 0 mismatches.

Open points:
- The trial order puts the series element beside the TVS rather than strictly terminal → S → TVS. This is refined when the V-7 option is fixed.
- RB S_A / S_B (candidate only) need about 2 × 1206 or TBU space under J5. Space is reserved, but the parts are not on the board because the baseline netlist has no RB series element.
- Bottom-side parts under THT terminals need a selective/wave solder keep-out check with the CM [OPEN].

## 2. Local decoupling (`decoupling_distance_a8.txt`)
- PCB B: ESP32-S3 U1's nearest +3V3 capacitor was 30.7 mm away (C1/C2 sat at the THVD2410 group). Trial: C2 100 nF and C1 10 µF moved to B.Cu beside the module +3V3 pin. DRC 82 → 75 (silk only, errors unchanged 16). Parity 284 pads, 0 mismatches.
- PCB A: **schematic gap, not a placement issue.** +3V3 has 41 ICs and 16 × 100 nF, so 25 ICs have no dedicated decoupling capacitor. 20 ICs have their nearest capacitor 10–38 mm away. Fixing this needs a schematic ECO (ECO-DEC-1: one 100 nF per IC at its VCC pin). That ECO also touches the safety-logic cluster, so it is listed as an EVT blocker for reviewer decision and is not done here.
- U1 (buck) nearest 24 V input cap 17.5 mm, U2 LDO input cap 23.5 mm — power block, not moved (reserved zone; RD-A9-03).

## 3. Pre-existing DRC errors found (not caused by the trial, rules not changed)

| Board | Error | Cause |
|---|---|---|
| PCB B | 12 × drill_out_of_range (0.2 mm vs 0.3 mm min) | ESP32-S3 module footprint thermal vias (pad 41) |
| PCB B | 4 × hole_clearance (0.194 vs 0.25 mm) | USB-C J1 footprint NPTH vs pad |
| PCB A | 25 × clearance (0.15 vs 0.20 mm, local override) | 0.5 mm-pitch VSSOP-8 (74LVC1G74) pad-to-pad |

These are footprint/fab-capability questions for EVT (JLC capability vs the board rules). They are listed as EVT blockers in RD-A9-06. No rule was relaxed.

## 4. Height and mating (`height_under_pcbB.txt`)
- The PCB B outline maps onto PCB A at y 123–158.7 (from the B2B pin-1/pin-72 alignment). Board gap 11.0 mm (B2B-1).
- Lowest clearance under PCB B: **C9 (CP_Elec 6.3×7.7) 3.3 mm**. Any ECO-PI-1 C9 part must be ≤ 8 mm high to keep ≥ 1 mm. Everything else has ≥ 8.4 mm.
- PCB B edge vs KEFA terminal courtyard: 0.5 mm in plan. Terminal height, plug insertion direction and the plug body vs the PCB B edge and enclosure need the KEFA drawing [OPEN, PO to supply STEP/drawing].
- Enclosure (own 3D-printed DIN 43880 6M): stack ≈ PCB A 1.6 + 11.0 + PCB B 1.6 + 3.3 (tallest PCB B top part, USB-C/ESP32), plus PCB A bottom parts (≤ 2.5 mm incl. the trial TVS). To be modelled after placement freeze (OI-A8-28). Heights are package nominals [VERIFY against STEP].

## 5. Not done
No routing. Safety-critical placement is not locked. The power block was not moved. The trial is not merged into the baseline boards.
