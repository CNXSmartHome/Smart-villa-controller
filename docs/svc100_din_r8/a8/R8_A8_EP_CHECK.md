# A8 IC package / exposed-pad check against manufacturer drawings (RD-A8-09)

| Ref part | Package | KiCad footprint in schematic | Manufacturer land data | Result |
|---|---|---|---|---|
| TPS4H160-Q1 (x2 SVC-200, x1 SVC-100) | PWP0028V HTSSOP-28 | Package_SO:HTSSOP-28 EP2.85x5.4 (pads +-2.8625, 1.475x0.4) | TI 4230409/A: pads 1.5x0.45 at 0.65 pitch, EP 5.62x2.94 board and stencil (0.125 mm stencil); row span value unlabelled in the copy read | **MISMATCH**: EP 5.4x2.85 vs TI 5.62x2.94; pad 1.475x0.4 vs 1.5x0.45. CNX footprint from the TI drawing required before layout. Row span **[VERIFY]**. |
| TPS26600 | PWP0016A HTSSOP-16 | Package_SO:HTSSOP-16 EP3.4x5 (pads +-2.775, 1.05x0.45) | TI PWP0016A EP 3.3x3.3 noted in an earlier session; the A8 fetch of the land pattern returned only the legal notice | **MISMATCH (provisional)**: KiCad EP 3.4x5 differs from the earlier-read 3.3x3.3. A wrong EP size changes solder/void and thermal results. **[VERIFY with full TI drawing]** before layout. |
| TPS7B8633-Q1 | KVU TO-252-5 | Package_TO_SOT_SMD:TO-252-5_TabPin3 | TI SBVS362D Fig 4-1 pinout 1 IN, 2 EN, 3 GND, 4 FB/NC, 5 OUT; thermal pad = GND | Pinout matches; tab tied to pin 3 = GND. Land dimensions vs TI KVU land pattern **[VERIFY]**. |
| TLV431B | DBZ SOT-23-3 | Package_TO_SOT_SMD:SOT-23 | TI SLVS139Z Table 4-1: REF 1, CATHODE 2, ANODE 3 | Symbol corrected in A8; matches. |
| ESP32-S3-WROOM-1 | module | RF_Module:ESP32-S3-WROOM-1 (Mac KiCad 10 library) | Espressif module datasheet | Pads 1-41 + EP present (A7 check). Antenna keep-out to be applied in layout. |
| KEFA KF2EDGRH | THT | CNX:KF2EDGRH-* (A8) | KEFA drawing (LCSC) | Dimension-based; hole/pitch/row taken from the drawing. 3.81 rear-row offset reads 1.15 (side view) vs 1.20 (PCB view) **[VERIFY with KEFA]**. |

Conclusion: two HTSSOP exposed-pad footprints do not match the TI drawings. They must be replaced by CNX footprints generated from the full TI land patterns before any production layout. This is not a blocker for a preliminary placement, and it is not closed.
