# RD-A14-02 — ECO-PWR-1 power coordination (IR-PWR-03 … 07)

Model: `calc/power_a14.py` → `calc/power_a14.out`. Model results are not test results; the items marked OPEN need a vendor answer, a transient simulation with vendor models, or a bench test (bench not authorised).

| ID | Topic | A14 result | Status |
|---|---|---|---|
| IR-PWR-02 | LT3086 pinout | Fixed and verified in KiCad (see A14-01) | CLOSED |
| IR-PWR-03 | F2 0466.500 vs SMBJ6.0A-Q, buck HS short | 96 cases (stiff 24/28.8 V, DIN PSU 3.75 A CC, small PSU 0.82 A CC; bulk ESR 0.05/0.5/1.5 Ω; short 0.02/0.2 Ω; VBR 6.67/7.37 V; I²t ×0.5/×1/×2): F2 reaches melting I²t in 0.015–0.50 ms in every case; +5V_BUCK ≤ 9.2 V; TVS ≤ 17 mJ and ≤ 302 W. The fuse is opened by the 220 µF bulk-capacitor dump, so a current-limited PSU does not stretch the time. L1 saturation shape changes the slowest case by < 1 % (L kept, 20 %, 5 %). | Model OK; OPEN: real clearing I²t/arc time at 24–29 V, Bourns SMBJ-Q pulse curve, double fault "bulk cap open + small PSU" (F2 at 160 % has no guaranteed opening time; TVS ~6 W continuous) |
| IR-PWR-04 | 3V3 clamp response | Corrected: start at 3.559 V (A13 used 3.541 V). 10.0 µC to 3.6 V → **11.0 µs** at ILIM max 0.91 A; **9.6 µs** with 1.8 A fast-trip overshoot for 1.5 µs; **6.1 µs** if the overshoot lasts 5 µs (delay not specified for VIN–VOUT < 2 V). A13 "17 µs" was wrong. TPS3700 path (tPHL 18 µs) is the latching second line, not the limiter. | OPEN — clamp must conduct > 1.8 A within ~6 µs; needs simulation/bench |
| IR-PWR-05 | L1 | TI table and design example: 33 µH, Isat > HS peak limit 1.95 A max (TI picked 2.5 A). Present 22 µH / 2 A is not acceptable. Proposed **FNR8040S330MT (C168133, Changjiang, 33 µH, 126 mΩ, 2.4 A listing)**; alternative Sumida CDRH8D43NP-330NC (C140607, 2.2 A). Footprint 6×6 → 8×8 mm. | Proposed for ECO-PWR-1 rev B; data sheet Isat definition/temperature to verify; not yet in the schematic |
| IR-PWR-06 | eFuse recovery vs safety latch | See table below. No path auto-restarts into a fault; every latched state ends only with a 24 V power cycle. | Analysis done; PO to accept "power cycle to recover" |
| IR-PWR-07 (new) | TPS26624 UVLO/OVP pin abs max 5 V | Divider puts UVLO at 0.266 × +5V_BUCK: exceeds 5 V above 18.8 V on +5V_BUCK. Only reachable if the HS shorts **and** the TVS is open (double fault); OVP still blocks within ~5 µs. | OPEN — options: accept as double fault / low-leakage clamp on EF_UVLO / separate UVLO divider; needs focused review |

## IR-PWR-06 state table (ECO-PWR-1 candidate)
| Event | What acts | Resulting state | Recovery |
|---|---|---|---|
| LDO load short / overload > 0.83–0.91 A | TPS26624 current limit, then latch-off (≤ 512 ms in limit); LT3086 ILIM 0.68–0.74 A normally acts first | +3V3 lost → PG_3V3 low → PWR_OK low → SFL/keep-alive logic drops outputs | TPS26624 latch resets only by SHDN/UVLO/VIN cycle. SHDN is a pull-up and +5V_BUCK stays up, so in practice **24 V power cycle**. CPU is unpowered, so firmware cannot reset it (intended). |
| LT3086 IN–OUT short (+3V3 rises) | TLV431/Q2 analog clamp (primary, timing OPEN), TPS3700 U4 → OV latch U5 → crowbar Q3 and BUCK_EN low via Q4 | Buck off, +5V_BUCK collapses (this also resets the eFuse), crowbar held | OV latch is powered from 24V_BUCK (+5V_LATCH): **24 V power cycle** |
| Buck HS short | SMBJ6.0A clamps +5V_BUCK, F2 opens (IR-PWR-03) | 24V_BUCK lost → buck, +5V_LATCH and everything after it off | Repair (F2 is not resettable) |
| +5V_BUCK OV without HS short (regulation fault) | TPS26624 OVP 5.74–5.98 V (non-latching), TLV431 clamp downstream | eFuse blocks while OV is present, re-enables after ~77 µs when OV clears | Automatic; OV latch path still covers +3V3 |
| Start-up | eFuse dVdT 1 ms on +5V_LDO; LT3086 CSET soft-start 6.1 ms into 2×150 µF | ≈ 0.18 A charge current + load, below both limits | — |

Observation for review: the eFuse FLT is only pulled up to +3V3 and taken to a test point. Because +3V3 is lost in the same event, FLT cannot be read by the CPU; a latched eFuse is visible only as "unit dead". Making the OV latch also pull EF_SHDN low would add a second cut, but that touches the fault-latch circuit and is not done without focused review.

## Not changed in A14
No schematic change for IR-PWR-05/07 yet: both need reviewer disposition (L1 changes the PCB A footprint; the UVLO fix changes eFuse thresholds).
