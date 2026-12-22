# RD-A10-03 — Power integrity rev 4

Baseline 1728d87. Status: **OPEN — the baseline is unchanged, candidates only**. Evidence: `calc/power_a10.py` → `.out` (it reads the native netlists of both boards and the ECO-DEC-1 candidate).

## Corrections and findings
1. **Capacitance recount (reviewer finding confirmed).** +3V3 excluding C9 is **23.7 µF (SVC-100) / 24.5 µF (SVC-200)** nominal, including PCB B (C1 10 µF + 100 nF parts) and ECO-DEC-1 (+2.1 / +2.5 µF). A9 counted 10.1 µF; its "191 µF for 150 µF" figure was wrong. 150 µF is out (max ≈ 207 µF > 200 µF frame).
2. **C9 100–120 µF** (reviewer range): max 146–171 µF, inside 200 µF. **But with C7 22 µF / 25 V (kept per LMR51610 Table 8-1) the 5× rule is not met**:
   - C_3V3 min is 98–115 µF vs 5 × C_5V max of 121 µF.
   - The instantaneous charge-sharing step after an LDO short reaches 3.61–3.66 V (ESP32-S3 abs max 3.6 V).
   - The rule is kept. A new OVP proof is required: model the TLV431/AO3401A clamp and the crowbar timing.
   - Candidate ways to meet both: C8 2.2 → 1 µF (5 × C5max = 114 µF → C9 120 µF meets it with ~0–1 µF margin, thin), a clamp-response proof, or a ±10 % polymer. All need review.
3. **Inductor:** L1 33 µH, Isat ≥ 2.34 A (A9 finding, unchanged; part OPEN).
4. **LDO reverse current:** at 24 V loss, +5V (≈ 20–27 µF) falls faster than +3V3 (≈ 110–170 µF), so VOUT > VIN. Candidate: a Schottky OUT→IN (1 A SMA class) [VERIFY with the TI reverse-current guidance and the OVP chain].
5. **Buck capacity:** the 5 V load is ≈ 0.46–0.51 A of the LMR51610X 1 A. A 1 A 3V3 rail would also need a 2 A-class buck.
6. **800 mA–1 A regulator study:**
   - ECO-5R requires a 40 V-input regulator (a buck high-side short must be survivable).
   - In the JLC DB and the TI/Infineon parts searched, 40 V automotive 3.3 V LDOs top out at **0.5 A** (TPS7B86/87/88, TLS850). TPS7B8733 (C3751895) and TPS7B8833 (C3746819) are pin-compatible-class **second sources only**, with no current gain.
   - **No 40 V 1 A fixed 3.3 V LDO was found.** LM2940-class (26 V operating input) and a 6 V sync buck after the 5 V buck are rejected, because they break the ECO-5R fault case.
   - **Recommended study: split +3V3** into two 40 V LDOs: LDO-B for PCB B (ESP32 + 3 × THVD2410, ≈ 466 mA peak) and LDO-A for PCB A logic/IOX (≈ 35–40 mA). This is an architecture ECO: each rail needs its own OV detection/latch input, PG, clamp and charge-sharing check. It needs a **focused review before any schematic work**.
7. **Hardware safety logic and output inhibit:** unchanged in every option.

## Decisions requested
1. Accept the 3V3 split-rail study, or keep the single 500 mA LDO with a measured load profile (SVC-200 at 501 mA estimated).
2. The OVP proof path for C7 22 µF + C9 100–120 µF: C8 → 1 µF and/or a clamp-response model.
3. Reverse-current Schottky: accept as a candidate.
