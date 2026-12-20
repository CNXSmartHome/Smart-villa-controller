# C62 — MPN selection (EVT-R7 closure, item 1)

**Selected:** Murata **GRM188R71H102KA01D**: 1000 pF ±10 %, 50 V DC, X7R, 0603 (1608 metric), LCSC C71653.
**Second source** (same value, size and dielectric, automotive grade): Murata GCM188R71H102KA37D.

## Requirements from the schematic and the TPS22918 datasheet
- **Circuit:** C62 sits between `LAN_CT` (U17 TPS22918DBVR pin 4, CT) and GND. U17 VIN is `+3V3` (pin 1), and U17 ON is `PSU_SENSE`. Verified in the fresh netlist.
- **Voltage rating:** the TPS22918 datasheet (Table 3) asks for a CT capacitor rated **≥ 16 V for VIN 1.2–4 V**.
  - With VIN = 3.3 V, ≥ 16 V is required.
  - The datasheet also recommends the higher rating at the band edges, and warns that effective capacitance drops as the applied voltage approaches the rating.
  - 50 V gives ample margin; DC bias derating at 3.3 V is negligible for X7R.
- **Value:** the datasheet characterises CT from 0 to 10 nF, measured with an X7R 25 V part.
  - Slew rate is SR ≈ 0.55 × CT + 30 µs/V, which gives about 580 µs/V at 1000 pF, so the rise time is ≈ 1.9 ms at 3.3 V (estimate).
  - The value 1 nF is unchanged from the schematic.
- **Dielectric and tolerance:** X7R ±10 % is consistent with the datasheet test condition. A C0G part is not required.

## Land pattern
| | Murata standard land, reflow, 1.6 × 0.8 mm | Board `svc_din:C_0603_1608Metric` (IPC-7351 nominal) |
|---|---|---|
| a — gap between lands | 0.6–0.8 mm | 0.65 mm (1.55 − 0.90) ✔ |
| b — land length | 0.6–0.7 mm | 0.90 mm (+0.2 mm) |
| c — land width | 0.6–0.8 mm | 0.95 mm (+0.15 mm) |

- The board land matches the gap and is larger than Murata's land in length and width. This is the same IPC-7351 nominal 0603 pattern used for every other 0603 on the board.
- Murata warns that lands larger than needed, with excess solder, increase the risk of the chip cracking when the PCB bends.
- **Decision proposed:** keep the board-wide IPC land for EVT, which keeps one 0603 pattern for assembly. Record it as a deviation from Murata's land, and check solder fillets and cracking at EVT assembly inspection (X-section/visual).
- Changing every 0603 to the Murata land would affect 84 footprints: 25 capacitors and 59 resistors on the `C_0603` and `R_0603` patterns. The Murata land applies to capacitors only. That needs DFM review with the assembler.
- The C62 pad orientation was already fixed to match the library in RD-152G (`0ae060c`).

## Change made
- Schematic `sheets/05_LAN_OPTION.kicad_sch`, C62 property `MPN`: "TBD CT capacitor" → "Murata GRM188R71H102KA01D".
- No change to the value, footprint or connectivity. Netlist parity is unchanged.
- Before BOM freeze, confirm stock and lifecycle with the distributor; the MPN is the same for JLC (C71653).
