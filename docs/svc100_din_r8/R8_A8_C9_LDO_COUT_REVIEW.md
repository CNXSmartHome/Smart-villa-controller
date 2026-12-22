# R8 A8 — C9 (+3V3 bulk) vs TPS7B86-Q1 output capacitor: focused review (RD-A8-BOM-REVIEW)

Status: **C9 REJECTED as specified. The replacement value needs a focused power review before any schematic change.**
Date: 2026-12-22. This is a screening calculation (`calc/c9_ldo_cout_a8.py` → `.out`). It is not a stability proof.

## Reviewer candidate C128504 (Panasonic 6SVPC220MV)

| Check | Evidence | Result |
|---|---|---|
| Capacitance / voltage | 220 µF ±20 %, 6.3 V, polymer (JLC/LCSC C128504 listing) | Same as the schematic value |
| ESR | 15 mΩ @100 kHz (listing) | Inside the TPS7B86 ESR window of 1 mΩ–2 Ω (TI SBVS362) |
| Package | SMD D6.3 × L6 mm | **Does not match** footprint `CP_Elec_6.3x7.7`. The pad pattern may be the same family, but this is **[VERIFY]**, so it stays unassigned |
| Lifetime | 2000 h @105 °C (listing) | Below the 5000 h CNX-RSC-001 target for bulk caps. Nichicon PCS0J221MCL1GS C2875233 (5000 h, 20 mΩ, D6.3×6) is an alternative **[Candidate]** |
| **Total +3V3 capacitance** | C9 + C10 (10 µF) + PCB B C1 (10 µF) + 20 × 100 nF, all on one net through B2B | **242 µF nominal, up to 290 µF at +20 %** |
| TPS7B86 COUT limit | SBVS362 rev C text: 2.2–200 µF. Rev D recommended-operating table: 2.2–220 µF | **Exceeded at nominal under both revisions** |

## Interaction with the A8 OVP charge-sharing rule

The A8 rule is C_3V3 ≥ 5 × C_5V. With C7 = 22 µF, the worst-case C_5V is 26.6 µF, so C_3V3 must be at least 133 µF minimum.

The screening table shows that **no C9 value meets both the rule and the 200 µF limit while C7 stays at 22 µF**:

- 150 µF reaches about 206 µF max.
- 120 µF reaches only about 109 µF min.

One screened example meets both limits: **C9 = 120 µF together with C7 = 10 µF.**

- C_3V3 range: 109–170 µF.
- Rule requirement drops to 67 µF.

C7 at 10 µF still needs the LMR51610 output-capacitor and ripple check. It is a change to the buck output and the OVP circuit, so it needs a focused power review and is **not** applied here.

## BOM state
C9 = **UNASSIGNED**. The regression test asserts this. C7 keeps its current X7R 22 µF part (C5252682).
