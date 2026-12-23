# A14-01 symbol pin audit vs manufacturer pin tables

Schematics: svc_pwr_pwr1.kicad_sch

| Symbol | Uses | Result | Mismatches | Source |
|---|---|---|---|---|
| 74xGxx:74LVC1G02 | 1 | PASS | - | TI SN74LVC1G02 (DCK) |
| 74xGxx:74LVC1G08 | 7 | PASS | - | TI SN74LVC1G08 Pin Functions (DBV) |
| 74xGxx:74LVC1G11 | 6 | PASS | - | TI SN74LVC1G11 Table 4-1 (DBV) |
| 74xGxx:74LVC1G123 | 2 | PASS | - | TI SN74LVC1G123 Table 4-1 |
| 74xGxx:74LVC1G14 | 3 | PASS | - | TI SN74LVC1G14 Table 4-1 (DBV) |
| 74xGxx:74LVC1G32 | 5 | PASS | - | TI SN74LVC1G32 Table 4-1 (DBV) |
| 74xGxx:74LVC2G08 | 1 | PASS | - | TI SN74LVC2G08 Pin Functions (DCT) |
| 74xGxx:74LVC2G14 | 2 | PASS | - | TI SN74LVC2G14 Figure (DCK; Table 4-1 descriptions mislabeled in TI text) |
| CNX:74LVC08APW | 1 | PASS | - | Nexperia 74LVC08A Table 2 (TSSOP14) |
| CNX:74LVC1G74 | 5 | PASS | - | TI SN74LVC1G74 Figure 5-1 (DCT and DCU, same pin-out) |
| CNX:74LVC32APW | 1 | PASS | - | Nexperia 74LVC32A (TSSOP14) |
| CNX:LMR51610 | 1 | PASS | - | TI LMR51610 Pin Functions (DBV) |
| CNX:LT3086-FE | 1 | PASS | - | ADI LT3086 Rev C, Pin Functions (FE16) |
| CNX:TLV431B | 1 | PASS | - | TI TLV431 Table 4-1 (DBZ) |
| CNX:TLV803S | 1 | PASS | - | TI TLV803 DBZ (pin-for-pin MAX803: 1 GND, 2 RESET, 3 VDD) - SECONDARY: TI figure text only |
| CNX:TPS26624-DRC | 1 | PASS | - | TI TPS2662x Table 6-1 (DRC) |
| CNX:TPS3700DDC | 2 | PASS | - | TI TPS3700 Pin Functions (DDC) |
| CNX:TPS4H160B | 2 | PASS | - | TI TPS4H160-Q1 Pin Functions (PWP, version B) |
| Interface_Expansion:TCA9555PWR | 2 | PASS | - | TI TCA9555 Pin Functions (PW) |
| Power_Management:TPS26600PWP | 1 | PASS | - | TI TPS2660 Pin Functions (PWP) |
| Power_Supervisor:TPS3808DBV | 3 | PASS | - | TI TPS3808 Table 5-1 (DBV) |
| Transistor_FET:DMP6050SSD | 3 | PASS | - | Diodes DMPH6050SSD DS38681 pin configuration (secondary copy; same as DMP6050SSD) |

Symbols failing: 0

Not in the reference table (KiCad official library symbol paired with its own library footprint, or candidate-only part to be checked when incorporated):

- Transistor_BJT:MMBT3904 (uses: 3)
- Transistor_FET:2N7002 (uses: 1)
- Transistor_FET:AO3400A (uses: 1)
- Transistor_FET:AO3401A (uses: 1)
