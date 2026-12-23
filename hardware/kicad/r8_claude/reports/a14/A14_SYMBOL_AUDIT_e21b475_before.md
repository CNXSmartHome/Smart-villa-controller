# A14-01 symbol pin audit vs manufacturer pin tables

Schematics: svc_pwr.kicad_sch, svc_pwr_pwr1.kicad_sch

| Symbol | Uses | Result | Mismatches | Source |
|---|---|---|---|---|
| 74xGxx:74LVC1G02 | 2 | PASS | - | TI SN74LVC1G02 (DCK) |
| 74xGxx:74LVC1G08 | 14 | PASS | - | TI SN74LVC1G08 Pin Functions (DBV) |
| 74xGxx:74LVC1G11 | 12 | PASS | - | TI SN74LVC1G11 Table 4-1 (DBV) |
| 74xGxx:74LVC1G123 | 4 | PASS | - | TI SN74LVC1G123 Table 4-1 |
| 74xGxx:74LVC1G14 | 6 | PASS | - | TI SN74LVC1G14 Table 4-1 (DBV) |
| 74xGxx:74LVC1G32 | 10 | PASS | - | TI SN74LVC1G32 Table 4-1 (DBV) |
| 74xGxx:74LVC2G08 | 2 | PASS | - | TI SN74LVC2G08 Pin Functions (DCT) |
| 74xGxx:74LVC2G14 | 4 | PASS | - | TI SN74LVC2G14 Figure (DCK; Table 4-1 descriptions mislabeled in TI text) |
| CNX:74LVC08APW | 2 | PASS | - | Nexperia 74LVC08A Table 2 (TSSOP14) |
| CNX:74LVC1G74 | 10 | PASS | - | TI SN74LVC1G74 Figure 5-1 (DCT and DCU, same pin-out) |
| CNX:74LVC32APW | 2 | PASS | - | Nexperia 74LVC32A (TSSOP14) |
| CNX:LMR51610 | 2 | PASS | - | TI LMR51610 Pin Functions (DBV) |
| CNX:LT3086-FE | 1 | FAIL | pin 2: symbol PWRGD / datasheet IMON/ILIM; pin 3: symbol TRACK / datasheet CDC; pin 4: symbol TEMP / datasheet RPWRGD; pin 5: symbol SHDN / datasheet SET; pin 6: symbol IN / datasheet OUT; pin 7: symbol IN / datasheet OUT; pin 10: symbol OUT / datasheet IN; pin 11: symbol OUT / datasheet IN; pin 12: symbol SET / datasheet SHDN; pin 13: symbol RPWRGD / datasheet TEMP; pin 14: symbol CDC / datasheet TRACK; pin 15: symbol IMON/ILIM / datasheet PWRGD | ADI LT3086 Rev C, Pin Functions (FE16) |
| CNX:TLV431B | 2 | PASS | - | TI TLV431 Table 4-1 (DBZ) |
| CNX:TLV803S | 2 | PASS | - | TI TLV803 DBZ (pin-for-pin MAX803: 1 GND, 2 RESET, 3 VDD) - SECONDARY: TI figure text only |
| CNX:TPS26624-DRC | 1 | PASS | - | TI TPS2662x Table 6-1 (DRC) |
| CNX:TPS3700DDC | 4 | FAIL | pin 3: symbol INB- / datasheet INA+; pin 4: symbol INA+ / datasheet INB- | TI TPS3700 Pin Functions (DDC) |
| CNX:TPS4H160B | 4 | PASS | - | TI TPS4H160-Q1 Pin Functions (PWP, version B) |
| CNX:TPS7B8633-Q1 | 1 | PASS | - | TI TPS7B86-Q1 Table 4-1 (KVU) |
| Interface_Expansion:TCA9555PWR | 4 | PASS | - | TI TCA9555 Pin Functions (PW) |
| Power_Management:TPS26600PWP | 2 | PASS | - | TI TPS2660 Pin Functions (PWP) |
| Power_Supervisor:TPS3808DBV | 6 | PASS | - | TI TPS3808 Table 5-1 (DBV) |
| Transistor_FET:DMP6050SSD | 6 | PASS | - | Diodes DMPH6050SSD DS38681 pin configuration (secondary copy; same as DMP6050SSD) |

Symbols failing: 2

Not in the reference table (KiCad official library symbol paired with its own library footprint, or candidate-only part to be checked when incorporated):

- Transistor_BJT:MMBT3904 (uses: 6)
- Transistor_FET:2N7002 (uses: 2)
- Transistor_FET:AO3400A (uses: 2)
- Transistor_FET:AO3401A (uses: 2)
