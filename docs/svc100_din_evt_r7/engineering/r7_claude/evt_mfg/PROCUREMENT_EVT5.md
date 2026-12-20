# Parts purchasing plan — 5 EVT units (R7I, Wi-Fi only)

Detailed table: `PROCUREMENT_EVT5.csv` (65 lines: main + HMI + mechanical/label; DNP parts excluded).
**Prices: "to quote".** No live prices this round. The budget figure from R7G RD-186 is USD ≈ 141 per unit at 10 pcs (estimate ±30 %, excludes tax and shipping).

## Quantity rules
- Per-unit quantity × 5.
- Spares:
  - small SMD passives / diodes / transistors: +20 %, at least 10;
  - ICs and connectors: +20 %, at least 1;
  - **relays: +4** (one spare set);
  - **PS1: +2** (unit #3 safety sample + 1 spare).
- Consolidate MPNs that appear on more than one line before ordering: GRM188R61E105KA12D, RC0603FR-07100KL, RC0603FR-071KL, B10B-PH-K-S, B3U-1000P.

## Supply split
| Group | Supply | Reason |
|---|---|---|
| PS1 IRM-10-5 | **CNX buys (consign)** | Must check the TÜV EN 61558 label / date code (CB DE 2-043198 covers 5 factories) |
| K1–K4 G5NB-1A4-EL-HA DC5 | CNX (authorised distributor) | Safety part, exact MPN (-HA sealed) |
| F1/F2 Schurter 3403.0279.11, RV1 TMOV14RP300E | CNX (authorised distributor) | Mains safety parts |
| ESP32-WROOM-32UE-N4 | turnkey or consign (authorised only) | Avoid counterfeits |
| Everything else | Assembler turnkey | **No substitution without approval** |
| Antenna Molex 146153-0100, HMI cable (PHR-10 + SPH-002T-P0.5S or a pre-made 1:1 assembly), printed enclosure, screws, labels | CNX | Mechanical / final assembly |

## Things to check before ordering
1. Stock and lead time of the safety parts (G5NB-…-HA, UMT-H, TMOV14RP300E, IRM-10-5 with the 61558 label) — these may set the schedule.
2. D39 is DNP (part TBD, RD-30) — do not buy.
3. U5/BT1 (RTC) and the LAN group — do not buy for EVT.
4. F5 is DNP — do not buy for EVT (this is the same MPN as F3/F4, which are bought).
5. Keep purchase records (lot/date code) for every safety-critical part (9 lines marked "safety_critical" in the CSV).
