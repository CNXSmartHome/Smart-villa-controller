# R8 A8 — C9/C7 focused power review, rev 2

Status: **OPEN. C9 = 120 µF with C7 = 10 µF stays a candidate only.**

| | |
|---|---|
| Disposition | Reviewer on d72a7be |
| Calculation | `calc/c9_c7_power_review_a8.py` → `calc/c9_c7_power_review_a8.out` (screening, no bench data) |
| Changes in this round | None to the schematic, PCB or BOM. C9 stays UNASSIGNED; C7 keeps 22 µF / C5252682 |

## 1. Datasheet basis
- **TPS7B86-Q1:** the reviewer asked for Rev E. On 2026-12-22 the newest revision on ti.com was **SBVS362D (Oct 2025)**, and no Rev E was found **[VERIFY with TI]**. Rev D recommended operating conditions:
  - COUT 2.2–220 µF, ESR 1 mΩ–2 Ω;
  - CIN 0.1 µF minimum, 1 µF typical;
  - IOUT up to 500 mA.
  - Rev C text said 200 µF maximum. Both limits are checked here.
- **LMR51610XDBVR** (400 kHz, PFM version):
  - High-side peak current limit 1.25 / 1.6 / 1.95 A.
  - The inductor's saturation current must exceed the peak current limit.
  - Input capacitor 2.2 µF or more, rated at 2× VIN.
  - The output-capacitor range for the internal compensation at 5 V is **[VERIFY table]**.

## 2. Findings

| # | Item | Result |
|---|---|---|
| 1 | Inductor FNR6045S220MT: Isat 2.0 A vs LMR51610 current limit max 1.95 A | **Tight.** 2.6 % margin at 25 °C. Isat at temperature is **OPEN** |
| 2 | +3V3 coincident peak: ESP32-S3 TX 340 mA + 3 × THVD2410 transmitting + logic | **≈ 501 mA, which exceeds the 500 mA LDO rating** when all coincide. With one bus transmitting it is about 417 mA. Needs a measured profile, or a firmware rule limiting simultaneous transmit (Codex). **OPEN** |
| 3 | Holdup if the LDO limits at 500 mA | 10–52 mV droop for 1–5 ms bursts with 120 µF. Acceptable as a screening value |
| 4 | LDO thermal (KVU) | 0.45–0.94 W. Tj ≈ 83–98 °C at 70 °C inside the enclosure (max 150 °C). The real copper area is **[VERIFY]** |
| 5 | Dropout | 5.1 V − 0.63 V = 4.47 V, comfortably above 3.3 V |
| 6 | C7 10 µF (DC bias about 80 % [ASSUMPTION]) | Buck ripple about 15 mV p-p in CCM. PFM ripple at light load, loop stability and load-step response are **OPEN** |
| 7 | TPS7B86 COUT and rule C_3V3 ≥ 5 × C_5V | 220 µF fails COUT for any C7. 150/10 passes the 220 µF limit but not the 200 µF one. **120/10 and 100/10 pass both limits and the rule.** With C7 = 22 µF only 150 µF passes the rule |
| 8 | ESR window | Polymer 18–34 mΩ in parallel with X7R: inside 1 mΩ–2 Ω **[VERIFY at 100 kHz]** |

## 3. Candidate parts (not assigned)

| Ref | Candidate | Evidence | Notes |
|---|---|---|---|
| C9 | KEMET A768EB127M1DLAE034, 120 µF 20 V polymer, 34 mΩ, D6.3×6 | JLC C1517637, 749 in stock, 2000 h at 125 °C | Needs a footprint change from CP_Elec_6.3x7.7 (the courtyard differs) and a placement check |
| C7 | Murata GCM31CR71C106KA64L, 10 µF 16 V X7R 1206 | JLC C126600, 20,485 in stock | Same 1206 pad |

## 4. Still needed before C9/C7 can close
1. LMR51610 output-capacitor and compensation check at 5 V.
2. Inductor Isat vs temperature, or a higher-Isat inductor in the same footprint.
3. Measured or simulated 3V3 load profile, or a transmit-coincidence limit (Codex).
4. PFM light-load ripple.
5. LDO thermal on the real layout.
6. Polymer lifetime at the enclosure temperature.
7. Load-step transient.
8. An ECO for the C9 footprint.
