# SVC-100 DIN EVT - DFM / DFT review (RD-23, RD-26) - internal review, NOT assembler feedback

Assembler DFM feedback has **not** been received (no quotation requested yet, see SUPPLIER-RFQ.md). This is the designer's own check list for the assembler to confirm.

## Assembly process (double-sided accepted for EVT, RD-23)
| Step | Content | Risk / question for the assembler |
|---|---|---|
| 1 | B side SMT reflow: 139 parts (passives 0603-2512, SOT-23, SOD, SMA, SOIC-8, TSSOP-8 U16, 5 x SMDIP-4 optos, BT1 holder, SW1 BOOT) | heavy bottom parts on the second reflow: SMDIP-4 (about 0.3 g) and BT1 holder - glue or reflow-only fixture? |
| 2 | T side SMT reflow: ESP32-WROOM-32UE, W5500 LQFP-48, AP63203, L1, C1, F1/F2 (Schurter UMT-H SMD) | F1/F2 large SMD fuses - land pattern per Schurter PG01_2 (D) |
| 3 | THT: J1 (MKDS 9-pole), J2, J3, J4 RJ45, J5 USB-C (THT shell legs), J6, JP1, K1-K4, PS1, RV1-RV5 | wave soldering is not possible with 139 bottom SMD parts without a pallet -> selective soldering or hand soldering. Bottom SMD keep-out around THT pins for the selective nozzle (typ. 3-5 mm) is **not** yet applied: 58 bottom SMD parts have a pad within 3.0 mm of a THT pad (C, computed). Assembler to state the nozzle keep-out or accept hand soldering for EVT; this is the largest open DFM risk of the double-sided layout. |

## Specific DFM items
1. Opto land pattern (SMDIP-4_W9.53mm, LTV-817S): KiCad library pattern, Lite-On recommended pattern not yet compared (FOOTPRINT-LIBRARY-EVIDENCE.md: PENDING).
2. U16 74LVC1G123DP TSSOP-8 (SOT505-2): Nexperia footprint not re-read; procurement still OPEN (BOM-ALTERNATES.csv).
3. J1 annular ring / drill for 2.5 mm2 conductors: PCB maker to confirm (carried over from RG-D-LAY).
4. Fiducials: **not placed yet** - add 3 per side (1 mm copper, 2 mm mask opening) before fabrication data.
5. Panelization / tooling: none defined; H1-H3 (3.2 mm NPTH) cannot be used as tooling holes on a panel rail - assembler to propose rails + tooling holes.
6. Silkscreen: 175 silk-over-copper and 118 overlap warnings to be cleaned.
7. Bottom height: tallest bottom parts 4.0 mm (SMDIP-4, assumed max; distributors list 3.5 mm nominal) - fixture and enclosure margin 1.0 mm (see ENCLOSURE-INTERFERENCE-EVT.md).
8. ESP32 module: antenna version UE (U.FL), so no copper keep-out under a PCB antenna is needed; the module footprint has 0.2 mm thermal vias (min drill set to 0.2 mm in the project) - confirm with the PCB maker or change to 0.3 mm.

## DFT
- 30 test points (TestPoint_Pad_D1.5mm), all on B.Cu, minimum pitch 3.17 mm, >= 8.05 mm from the board edge, none inside MAINS_ISO: power (PSU_SENSE, +5V_PSU, +5V, +3V3, VBUS, RLY_5V, 2 x GND), boot/UART (EN, IO0, U0TXD, U0RXD), RS-485 (TX, RX, A, B), relay chain (RLY_INH, RLY_ARM, ARM_Q, GATE1-4, COIL1-4), PSU_OK, USB_EN, PULSE.
- Single-sided bed-of-nails from the bottom is possible; the fixture plate needs pockets for bottom parts (max 4.0 mm). No MAINS net has a test point: mains tests (hi-pot, EVT-10..15) are separate and only in an approved lab.
- Not covered by TPs: W5500 SPI/clock, DI1-DI4 node after the opto, HMI cable signals (testable at J6), I2C (testable at J6).
- Programming: UART0 + EN/IO0 at TPs and via USB-C (CH340C).
