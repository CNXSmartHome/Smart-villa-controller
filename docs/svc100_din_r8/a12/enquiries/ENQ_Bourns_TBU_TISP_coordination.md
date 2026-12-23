# DRAFT — technical enquiry to Bourns (NOT SENT; PO approved sending 2026-12-23, channel to be confirmed)

**Subject:** Coordination of TBU-CA065-200-WH with TISP4070H3BJ (and 2036-15-SM GDT) on a 3.3 V RS-485 line with a 57 V DC miswire requirement

**Questions**
1. **TISP impulse breakover at the node dv/dt we expect.** With only ≈ 200 pF on the node, a CM 1.2/50 surge gives dv/dt of 1–30 kV/µs (model). The datasheet impulse V(BO) of 78 V max is specified at ≤ 1000 V/µs and di/dt 20 A/µs. What V(BO) should we design for at 5–30 kV/µs? Is there a curve?
2. **I(BO) vs TBU trigger.** I(BO) is 0.15–0.6 A and the TBU-CA065-200 Itrigger is 0.2–0.4 A. Can the TBU block before the TISP switches, leaving the TISP in its breakdown region (≈ 70–78 V) for the TBU blocking time? Is this coordination recommended? If not, which TISP/TBU pairing is?
3. **Temperature.** What are the VDRM / V(BO) and IH temperature coefficients from −20 °C to +70 °C ('normalised breakover voltage vs Tj' and 'normalised holding current vs Tj')? Our model assumes +0.1 %/K for V(BO) and −0.6 %/K for IH; please confirm or correct.
4. **57 V DC miswire at −20 °C.** Is breakdown conduction of a few mA to ≈ 20 mA (≈ 1 W) at 57 V allowed continuously for the SMB package? If not, which standoff would you recommend (e.g. a 64 V-class part)?
5. **TBU reset.** What is the reset time after |V| < Vreset (typ 16 V), and the min/max Vreset spread?
6. **Land pattern.** Please confirm the TBU-CA DFN pad-2 requirements (no traces or vias under the pad, stencil aperture), and the 2036-15-SM-RPLF land pattern / holdover at 80 V.

## Added A13 (TISP4040L1 as a low-voltage "SIDAC" per TI TIDA-060027)
7. TISP4040L1AJ: what are the minimum and typical I(BO)? The datasheet gives ±0.8 A max at 0.8 A/ms. At currents of 0.05–0.8 A the device stays in breakdown at ~26–40 V.
8. What breakdown-region dissipation and energy can the SMA package withstand vs time (0.1–10 s)? Is there a curve?
9. Is there a VLV thyristor with I(BO) below ~50 mA, or a recommended PPTC (Vmax ≥ 72 V DC) to coordinate with it for a 57 V DC fault from a 10–500 Ω source?
