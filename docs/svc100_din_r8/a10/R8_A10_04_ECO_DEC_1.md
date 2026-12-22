# RD-A10-04 — ECO-DEC-1 candidate: local decoupling on PCB A

Approved by the reviewer as a candidate. **Not merged into the baseline** schematic or PCB.

## What was done
- On the A8 placement, the existing 16 × 100 nF on PCB A +3V3 were matched to their nearest IC (greedy, distances 1.1–24 mm).
- The remaining **25 ICs** each get a new **100 nF X7R 0603** (CC0603KRX7R9BB104, C14663, 50 V; rail 3.3 V → ≥ 10 V required). The cap is to be placed at the IC's VCC pin in layout.
- All 25 caps are 74LVC logic, TPS3808, TCA9555 and similar. Their datasheets give 0.1 µF as the typical bypass, so 100 nF is used for every one; none of them names a different value [VERIFY per datasheet at layout].
- Variant follows the IC: 4 caps are SVC-200 only, for U26/U33/U42/U44. Result: **SVC-100 +21, SVC-200 +25**.
- New ICs: U9, U10, U11, U13, U16, U17, U18, U19, U23, U26, U27, U29, U30, U31, U33, U35, U36, U37, U38, U39, U40, U42, U44, U46, U47 → C62…C86.

## Evidence (KiCad 10 on the Mac)

| Check | Result |
|---|---|
| ERC `candidates/a10_dec/svc_pwr_dec.kicad_sch` | 0 errors / 0 warnings |
| check_netlist (intended vs exported) | 380 comps, 233 nets, 0 / 0 |
| Parity vs baseline A10 netlist | 25 new parts only (C62–C86), 0 removed, 0 value/footprint changes, 0 nets changed after removing the new parts; 25 pins on +3V3, 25 on GND |
| BOM delta | `candidates/a10_dec/reports/ECO_DEC_1_BOM_DELTA.csv` |
| Power budget | added capacitance counted in RD-A10-03 |

## Note on PCB B
The A9 placement trial moved PCB B C1/C2 to the ESP32. Each THVD2410 keeps its own 100 nF (C6/C7/C8, nearest 1.6–4.6 mm), so the RS-485 parts do not lose local decoupling.

## To merge (after reviewer acceptance)
The baseline schematic is generated with random UUIDs. Merging means one of:
- (a) add the 25 symbols to the baseline schematic in KiCad, then run "Update PCB from Schematic"; or
- (b) regenerate the baseline and re-link the PCB.

Option (a) keeps every existing UUID. It will be done together with the V-7 and power ECOs in one controlled schematic change.
