# RD-A13-01 — V-7: TI TIDA-060027 approach (PTC + low-voltage thyristor) vs reference

Status: **V-7 OPEN**. No candidate is merged. Evidence: `calc/v7_ptc_sidac_a13.py` → `.out` (steady-state and trip-time arithmetic; not SPICE, not a test).

## TI reference design (read from TIDUER9 / TIDM152)
- Parts: Littelfuse TRF250-080U PTC + Bourns TISP4015L1AJR-S (±15 V) + **THVD1500** (±18 V abs max).
- Tests: 70 V DC on A, and on A+B (repeated to 100 V), plus 120 V AC. The bus pin stayed at ≈ 13 V.
- **Not covered:** surge testing, and mid-impedance sources.
- TI's own limitations: the PTC/thyristor RC lowers data rate and amplitude, and the B-line offset after a fault.

## Parts checked for our version (JLC parts DB, 2026-12-23)
- **TISP4040L1AJR-S**, C3225055, Bourns, SMA, 243 pcs (BJ/SMB version C2650089, 604 pcs).
  - VDRM 25 V, V(BO) 40 V, **impulse V(BO) 63 V** (< THVD2410 70 V).
  - I(BO) ≤ 0.8 A, IH ≥ 50 mA.
  - ITSP 120 A 8/20, 30 A 10/1000.
- **1206L010/60WR**, C2153714, **Littelfuse**, 7,349 pcs.
  - 0.10 A hold, 0.25 A trip, **Vmax 60 V DC**, 1.5 s at 0.5 A, 1.5–10 Ω.
  - 72 V and 85 V versions in the DB are **LUTE** (MPN-equivalent; IR-AVL-01 OPEN class, not accepted).
- **TRF250-120** C58904 (Littelfuse, through-hole, 60 V) and **RXEF010** C5392 (Littelfuse, through-hole, listed 60 V) are alternatives.

## Results
- **Clamp level:** approach B (PTC + TISP4040L1) keeps the THVD2410 bus pin ≤ 40 V DC / 63 V impulse. This solves the "> 70 V" problem of approach A (TBU + TISP4070: CM 69–87 V).
- **New hole, mid-impedance DC fault (Rs ≈ 10–500 Ω):** 42 of the modelled cases fail.
  - The current is below I(BO) (≤ 0.8 A), so the thyristor never switches on. It sits in breakdown at 26–40 V and dissipates 1–16 W, while the PTC trips slowly (e.g. 57 V / 100 Ω → 8 W for ≈ 6 s, 48 J) or not at all.
  - Approach A has no comparable case at 25 °C. Its weak point is cold standoff (0.39–1.06 W at −20 °C).
- **Surge:** with only the PTC (1.5 Ω), the DM 0.5 kV peak is 142 A and CM 1 kV is 285 A, against ITSP 120 A 8/20.
  - About 10 Ω pulse-rated series R per leg is needed. That costs about 30 % of the differential swing [VERIFY RS-485 1.5 V minimum].
  - A GDT does not help the thyristor (the node is clamped, so the GDT sees only I×R).
- **Hybrid TBU + TISP4040L1:** rejected. The TBU caps current at 0.2–0.4 A, below I(BO), which leaves the thyristor in breakdown at 5–16 W.
- **MAX13442E + TISP4070:** stays a fallback (only 2 V margin, per the reviewer).
- The 57 V miswire target is **kept**, as the reviewer required.

## What would close it
1. **Bourns data:** minimum/typical I(BO) and breakdown energy vs time for TISP40xxL1 (enquiry items 7–9 added; not sent).
2. **TI data:** a THVD2410 transient rating above 70 V (enquiry drafted; not sent).
3. If both answers are unfavourable, a bench comparison of A and B after energizing approval.

Sending either enquiry needs PO approval.
