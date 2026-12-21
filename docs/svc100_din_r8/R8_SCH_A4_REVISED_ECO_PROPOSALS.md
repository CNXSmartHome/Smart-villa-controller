# R8 A4 — Revised ECO proposals for focused review (NOT incorporated)

The reviewer rejected ECO-3, ECO-5 and ECO-9 as proposed. A rejected ECO needs a revised focused review before it can enter the accepted schematic. The three revisions below are proposals only. **None of them is drawn in `svc_pwr.kicad_sch`.**

Every value marked **[VERIFY]** has not yet been checked against the manufacturer's min/max data.

---

## ECO-3R — Driver FAULT input conditioning

**Problem (reviewer).** The BAT54 clamp to 3V3 backfeeds an unpowered rail and creates phantom power. The redesign must cover:
- the powered and unpowered state;
- positive and negative fault voltages;
- ground loss;
- an open or partially mated connector;
- HIGH/LOW margins and unspecified leakage.

**Scope note.** In A4 the TPS4H160 FAULT pins never leave PCB A. They are on-board open-drain nets, not field wiring. Their worst plausible fault is therefore a driver failure, either FAULT shorted to VS (24 V) or a damaged pin. A connector fault cannot reach them.

**Proposal.**
1. Each driver FAULT pin goes through a 4.7k series resistor to its own node FLT_Lk. FLT_Lk has a BZT52C4V7S zener to GND **[VERIFY Vz at 0.1–5 mA, min/max]**. There is no diode to 3V3.
2. FLT_Lk is pulled up with 47k from +3V3 through a series Schottky. The Schottky blocks current from FLT_Lk into an unpowered 3V3.
3. The per-driver lines are combined in logic (74LVC1G08, Ioff-protected inputs) instead of a wired-AND.

**Margins to prove (from datasheet min/max).**

| Case | Argument | Values / status |
|---|---|---|
| LOW | VOL(FAULT) ≤ 0.2 V at 2 mA (SLVSCV8E) plus 47k pull-up current through 4.7k: 3.3/51.7k ≈ 64 µA → +0.3 V | ≈ 0.51 V vs VIL 0.8 V |
| HIGH | 3V3 min − Vf(Schottky, at 64 µA and minimum temperature) − LVC input leakage × 47k | Must be ≥ VIH 2.0 V. **[VERIFY Vf max at −40 °C]** |
| FAULT shorted to 24 V | Current = (24 − Vz)/4.7k ≈ 4.1 mA | Zener dissipation ≈ 19 mW. The LVC input sees ≤ Vz max, which must be ≤ 5.5 V abs max (Ioff) **[VERIFY]** |
| Negative voltage | The zener conducts forward and clamps at about −0.8 V. The LVC input abs max is −0.5 V. | **Needs a 1k series resistor in front of the LVC input; input clamp current ≤ 50 mA is then met [VERIFY]** |
| Unpowered 3V3 | The Schottky blocks; the LVC input has Ioff, so there is no backfeed path | Zener leakage only |
| Ground loss on the driver | The TPS4H160 shuts its outputs (SLVSCV8E §loss of GND); the FAULT pin voltage is not specified | The node goes to an undefined but zener-clamped level. With both readings possible the logic must default to fault → use the zener-clamped node with the pull-up **[REVIEW]** |

**Open questions for the reviewer.** Is one OUT_FAULT_N line per driver into the SFL required, or is the logic AND enough?

---

## ECO-5R — Independent 3V3 overvoltage shutdown

**Problem (reviewer).** The previous trip point (4.9–5.5 V) was above the ESP32 absolute maximum of 3.6 V. Q_OV was not independent. The zener current calculation was wrong. The redesign must cover:
- threshold, tolerance, hysteresis and response time;
- failure of downstream transistors;
- fault energy and fuse I²t / interrupt rating;
- no assumption that the TVS shorts or that the fuse opens.

**Proposal.** Put an OVP-capable eFuse or load switch between the buck output (+3V3_BUCK) and +3V3. Candidate class: TPS25947 / TPS2595x, with an adjustable OVP pin **[VERIFY part, accuracy, response time]**.

- **Threshold.** OVP trip ≤ 3.50 V including the ±1.5 % class accuracy of the reference and divider tolerances. That is ≥ 0.10 V below 3.6 V, and it must stay above the buck regulation maximum of 3.373 V. The window is narrow: 3.373 to 3.45 V. **This is the key feasibility question.**
- **Independence.** The OVP comparator is inside the eFuse and powered from its input. It shares no transistor with the safety logic.
- **When the eFuse output turns OFF**, the 3V3 loads lose power. The safe state then follows the unpowered-logic analysis: driver IN pins pulled down, outputs OFF.
- **Energy path when the buck high-side shorts.** The buck input is 24 V through the 0466.500 fuse (0.5 A, I²t 0.006 A²s, 63 V / 50 A interrupt). The eFuse must withstand 24 V on its input. This needs an eFuse with VIN abs max ≥ 30 V, or a front-end sized accordingly **[VERIFY]**. Otherwise the eFuse becomes the failure point.
- **SMBJ3V3.** Keep it as a secondary surge clamp only. Nothing in the argument relies on it shorting.
- **Not relied on:** TVS short, fuse open, crowbar behaviour.

**Alternative if no eFuse with VIN ≥ 30 V and OVP accuracy fits.** Use a second buck stage limited by its own input range, or an LDO post-regulator with an absolute input limit. Present both in the focused review.

---

## ECO-9R — RS-485 line protection: surge separated from sustained DC miswire

**Problem (reviewer).**
- The PTC was rated 48 V, below the 52.8 V fault voltage.
- The SMAJ58CA clamp at 93.6 V exceeds the THVD2410 ±70 V bus rating.
- The BAT54WS reverse rating was unproven.
- The 1 W terminator does not survive until the PTC trips.
- Bias resistor and DIP switch survival were unproven.
- A 24 V miswire may not trip the PTC.

**Requirements restated.**
- 24 V and 48 V ±10 % on A/B in both polarities, differential and common-mode.
- Termination ON and OFF; board powered and unpowered.
- Signal integrity at 115.2 kbit/s on 600 Ω / 120 Ω.

**Proposal.**
1. **Sustained DC element.** A TBU-class series current limiter (Bourns TBU-CA, TBU-P series class) in A and in B. It trips in microseconds at about 100–200 mA and blocks the full fault voltage, not just limiting current. **[VERIFY: impulse withstand, Vimp ≥ 60 V for 52.8 V, trip current min/max, series resistance about 20 Ω vs bus budget, part availability]**
2. **Surge element.** A TVS on the transceiver side of the TBU, with clamping ≤ 70 V at its rated Ipp so that the THVD2410 abs max holds. It must not conduct at 52.8 V continuous. This needs a standoff of about 54–58 V, but the clamp of such parts is about 90 V, which conflicts. **Resolution:** place the TVS on the connector side and let the TBU take the DC; or use a two-stage arrangement (GDT/TVS outside, TBU, low-voltage TVS about SMAJ30CA inside). The inner TVS then only sees post-TBU energy **[VERIFY coordination]**.
3. **Termination and bias.** These sit on the transceiver side of the TBU. With 48 V across A/B and termination ON, the TBU limits the current to about 0.2 A for microseconds, then blocks. The 120 Ω resistor sees I²t ≈ 0.04 A² × µs, which fits in its pulse rating **[VERIFY pulse curve]**.
   - The previous conflict: normal driver current is about 46 mA, against a 24 V fault through 560 Ω bias of about 43 mA. A current threshold alone therefore cannot separate a fault from normal operation. A TBU trip threshold of ≥ 100 mA min keeps normal operation untripped. A 24 V miswire is caught because without the TBU the current would be about 200 mA (24 V / 120 Ω), which exceeds the threshold. The bias resistors are on the protected side.
4. **Unpowered state.** The THVD2410 bus pins are high-impedance when unpowered, within ±70 V. The 560 Ω bias to +3V3 could backfeed through the protected node into an unpowered rail. A series Schottky on the bias, or bias only when powered (DIP plus 3V3 switch), is required **[REVIEW]**.

V-7 stays OPEN until this goes through focused review plus surge and miswire bench tests (B-9, B-10).
