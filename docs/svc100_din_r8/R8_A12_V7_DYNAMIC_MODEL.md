# RD-A12-02 — V-7 dynamic protection model rev 2

Status: **V-7 OPEN**. Candidate kept: TBU-CA065-200-WH (C913221) + TISP4070H3BJR-S (C911387) + THVD2410, with the GDT 2036-15 primary still under study. MAX13442E is a fallback only. Evidence: `calc/v7_dynamic_a12.py` → `.out`. This is an arithmetic model of datasheet limits, not SPICE and not a measurement.

## A11 defect corrected
- `v7_dynamic_a11.py` set the node peak to a fixed 78 V when the TISP fired (reviewer finding).
- Rev 2 derives V(BO) from the node dv/dt by interpolating between the two datasheet points (750 V/ms → 70 V; 1000 V/µs → 78 V). Above 1000 V/µs it extrapolates, and those rows are **flagged**.
- Rev 2 also models these, with the values taken from the Bourns datasheet:
  - the breakdown region up to I(BO) (0.15–0.6 A);
  - on-state switching;
  - holding current with temperature;
  - VDRM/V(BO) temperature derating [VERIFY coefficients];
  - parasitic L in the TISP branch (10/25 nH) with an implicit LC step;
  - node capacitance;
  - TBU blocking and reset (Vreset 12–20 V).
- TISP surge rating corrected in the A11 documents: ITSP **300 A 8/20 µs, 100 A 10/1000 µs**.

## Results
1. **DM surge (0.5/1 kV, 2 Ω):** node ≤ 46 V. The TBU limits the current to ≤ Itrigger, and the 120 Ω AC termination to the other leg holds the node down, so the TISP does not reach breakover.
2. **CM surge (both legs; the termination carries nothing):**
   - With only ≈ 200 pF on the node, dv/dt is 1–30 kV/µs. This is outside the 1000 V/µs test condition, so V(BO) is extrapolated (flagged).
   - The node reaches **69–87 V**. The TISP can stay in breakdown without switching, because the TBU current (≤ 0.4 A) can be below I(BO) (up to 0.6 A).
   - **The THVD2410 ±70 V abs max is exceeded in most CM rows.**
3. **CM sensitivity:** adding 1.2–2.4 nF per leg brings dv/dt inside the datasheet range, but the node still reaches 64–78 V. Capacitance does not close the issue, and its signal-integrity cost is not yet checked.
4. **DC miswire 28.8 / 57 V, Rs 0.5–1000 Ω, −20/25/70 °C:**
   - No TBU trip/reset cycling.
   - **6 cases of continuous TISP breakdown conduction at −20 °C, 0.39–1.06 W** (57 V, Rs 50–200 Ω). Cause: the derated standoff (≈ 55.4 V) is below 57 V while the current stays under the TBU trip. This is the VDRM-margin risk; it needs the Bourns curve or a higher-standoff part.
5. **Surge during a 57 V miswire:** no latch. The TBU stays blocked while 57 V − Vnode > Vreset, and the TISP current falls below IH.

## Conclusion
- With a 58 V standoff protector, the bus pins see ≥ 70 V on CM surges. With the THVD2410 rated ±70 V, a protector that clamps below 70 V **and** stands off 57 V does not exist with margin.
- The options for the reviewer are:
  - (a) a TI transient rating above 70 V (enquiry drafted);
  - (b) a transceiver with a higher bus rating plus a protector between 57 V and that rating, for example a ±80 V part with only ~2 V margin today (insufficient — reviewer);
  - (c) a lower miswire target agreed by the PO;
  - (d) the GDT primary limiting the CM energy, plus a bench proof.
- **No PASS.**

## Enquiries (drafts, NOT sent — external contact needs PO approval)
- `a12/enquiries/ENQ_TI_THVD2410_transient.md`
- `a12/enquiries/ENQ_Bourns_TBU_TISP_coordination.md`
