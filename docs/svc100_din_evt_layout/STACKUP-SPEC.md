# SVC-100 DIN EVT main PCB - stack-up specification (RD-22, RD-26)

Embedded in `hardware/kicad/svc100_din_main_evt/svc100_din_main_evt.kicad_pcb` (board setup). The HMI PCB is a separate 2-layer 1.6 mm FR-4 board.

| # | Layer | Material | Thickness | Use |
|---|---|---|---|---|
| 1 | F.Cu | copper, 1 oz finished | 0.035 mm | components (81 top parts incl. all THT), MAINS tracks, signal |
| - | prepreg | 7628 FR-4 (JLC-style) | 0.2104 mm | - |
| 2 | In1.Cu | copper 0.5 oz | 0.0152 mm | **solid GND reference plane** (SELV area only) |
| - | core | FR-4 | 1.065 mm | - |
| 3 | In2.Cu | copper 0.5 oz | 0.0152 mm | +3V3 pour + secondary routing (SELV area only) |
| - | prepreg | 7628 FR-4 | 0.2104 mm | - |
| 4 | B.Cu | copper, 1 oz finished | 0.035 mm | 139 bottom SMD parts, test points, signal |

Total 1.6 mm (+/-10 %), finish ENIG (flat pads for 0.5 mm LQFP-48 and double-sided reflow), green mask both sides, white legend both sides. Material assumption: FR-4 CTI >= 175 V, material group IIIa (A) - this is what the 6.4 mm creepage figure is based on; a CTI >= 600 V laminate is not assumed.

## Why 4 layers (RD-22 "evaluate 4-layer vs 2-layer")

| Criterion | 2-layer | 4-layer (chosen for EVT) |
|---|---|---|
| ESP32 RF/ground, W5500 25 MHz + 100 MHz-edge SPI, USB 2.0 FS | GND return broken by bottom-side parts (139 of 220 parts are on B) | continuous In1 GND directly under both outer layers |
| AP63203 hot loop | loop return through vias/pour gaps | short return on In1 (0.21 mm below F.Cu) |
| Routing density 100 x 85 mm, 220 parts, ~45 % of the area is the MAINS_ISO keep-out | not feasible without long detours (estimate, not routed) | two extra signal/power layers in the SELV area |
| Mains insulation | outer layers only | inner layers are **excluded** from the MAINS_ISO area for SELV copper (rule area on all 4 layers), so inner layers add no SELV-to-MAINS path. MAINS crossings on inner layers exist only inside the MAINS zone (functional insulation between MAINS nets, F1/F2 3.0/3.2 mm rules) |
| Cost (EVT quantity) | lower | higher; accepted for EVT. Production re-evaluation is a stage-6 item |

## Insulation notes for inner layers
- Inner-layer MAINS tracks: one In1.Cu and one In2.Cu MAINS track chain in the final routing run. Distance through prepreg between layers is **not** counted as reinforced insulation: no SELV copper may lie above or below MAINS copper inside MAINS_ISO (enforced by the rule area and the DRC rule "No SELV tracks or vias inside the MAINS isolation map").
- Solid insulation through the board (distance through insulation, DTI) is not used as a safety argument anywhere in this layout. Whether the product standard (SD-2A) needs a DTI value for inner-layer MAINS copper is an open SD-2A question.

## Fabrication notes for the RFQ
min track/space 0.15/0.15 mm (signal), via 0.45/0.2 mm (ESP32 module thermal vias 0.2 mm drill come from the library footprint), MAINS track 1.0 mm, MAINS via 1.2/0.6 mm, impedance control not required for EVT (USB FS, 10/100 Ethernet after magnetics: short traces), IPC class 2.
