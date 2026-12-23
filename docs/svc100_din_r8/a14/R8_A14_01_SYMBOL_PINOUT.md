# RD-A14-01 — LT3086 pinout (IR-PWR-02) and custom-symbol audit (IR-SYM-01)

Status: **CLOSED for pin mapping** (KiCad 10 ERC/netlist/DRC re-run on the Mac). Not a safety approval; no physical test.

## Findings
| ID | Severity | Where | Finding | Fix |
|---|---|---|---|---|
| IR-PWR-02 | P0 | ECO-PWR-1 candidate U2 (LT3086EFE) | 12 of 16 signal pins mapped wrong (IN/OUT swapped, control pins shifted). ERC/parity passed because they check against the generator's own symbol. | Symbol and net map rewritten from ADI LT3086 Rev C Pin Functions (FE column). |
| IR-SYM-01 | P0 (new, baseline) | Baseline U4 (3V3 OV latch comparator) and U8 (GND-sense comparator), TPS3700DDC | Symbol had INA+ on pin 4 and INB- on pin 3. TI DDC: pin 3 = INA+, pin 4 = INB-. As drawn, U4 OUTB (OV_TRIP_N) would see +5V_LATCH (> 0.4 V) and assert permanently → OV latch/crowbar set at power-up; U8 would monitor the wrong node. | Pin numbers fixed in the symbol (positions unchanged, so every net keeps its function), PCB pads 3/4 nets swapped on U4/U8 (board unrouted), intended map updated. No circuit/topology change. |

Design intent re-checked against TI behaviour: OUTB goes low when INB- rises above ~0.4 V (U4: OV_SNS → OV_TRIP_N; U8: GSENSE_F → GND_OK); INA+ held above threshold keeps OUTA high (unused comparator). Intent was right, only the pin numbers were wrong.

## Audit method (new, repeatable)
- `gen/symbol_pin_reference.csv`: manufacturer pin table for 27 symbols, with source per symbol.
- `gen/a14_symbol_audit.py`: compares every symbol's pin number→name with the reference, and on the KiCad netlist checks that GND/VCC pins sit on supply nets and outputs are not tied to supplies (covers KiCad 74xGxx symbols whose pin names are blank).
- Result on e21b475 (before): **2 FAIL** (LT3086-FE, TPS3700DDC) → `reports/a14/A14_SYMBOL_AUDIT_e21b475_before.md`.
- Result now: baseline PCB A + PCB B **0 FAIL**, ECO-PWR-1 candidate **0 FAIL**.

## Verification (KiCad 10, Mac)
| Check | Baseline svc_pwr | ECO-PWR-1 candidate |
|---|---|---|
| ERC | 0 / 0 | 0 / 0 |
| check_netlist (generator intent vs KiCad netlist) | 380 comps / 233 nets, 0 / 0 | 399 / 246, 0 / 0 |
| PCB ↔ netlist pad parity | 0 / 1152 | (no PCB) |
| DRC | 0 errors, 407 silkscreen warnings (unchanged from A13, no rule changed) | — |

KiCad netlist confirms: U4 3 INA+ = +5V_LATCH, 4 INB- = OV_SNS, 6 OUTB = OV_TRIP_N; U8 3 INA+ = TPS3700_INA, 4 INB- = GSENSE_F, 6 OUTB = GND_OK; LT3086 IN 10/11/SHDN 12 = +5V_LDO, OUT 6/7 = +3V3, SET 5, RPWRGD 4, IMON/ILIM 2, PWRGD 15, TEMP 13, CDC 3 and TRACK 14 NC.

The candidate also now carries ECO-PKG-1 (SN74LVC1G74DCTR, C840104), same as the baseline.

## Still open
- 9 symbols from the KiCad official library are not yet in the reference table (ESP32-S3-WROOM-1, USB-C receptacle, USBLC6-2SC6, MMBT3904, 2N7002, AO3400A, AO3401A, switches). AO3401A: AOS datasheet text extraction did not give pin numbers — needs the package drawing.
- TLV803S reference is secondary (MAX803 pin-for-pin statement + TI figure text).
- DMPH6050SSD reference from a third-party copy of Diodes DS38681 (Diodes site not reachable).
- Candidate-only V-7 parts (TBU-CA065, 3-pole GDT) to be added when that candidate is incorporated.
