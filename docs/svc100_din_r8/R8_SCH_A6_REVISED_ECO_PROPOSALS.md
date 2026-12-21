# R8 A6 — OVP and bus-protection feasibility, revised ECOs (concept / feasibility only)

None of these ECOs is in the A6 schematic.
- **[VERIFY]** marks a value that still needs manufacturer min/max data.
- **[REVIEW]** marks a point that needs a reviewer decision.

## ECO-5R rev 3 — Option B: buck at 5 V, then an HV LDO to 3.3 V (feasibility)

**Why TPS7B81 was dropped.** The reviewer noted it is limited to 150 mA. The candidate is now **TPS7B86-Q1**, fixed 3.3 V:
- input 3–40 V (42 V absolute maximum);
- 500 mA output;
- current limit 540 / 780 mA (min / max);
- dropout max 475 mV at 450 mA (DDA package), 575 mV at 500 mA (KVU package);
- accuracy ±0.85 % (DDA);
- thermal shutdown 175 °C typ with 20 °C hysteresis — typical only;
- θJA 41.8 °C/W (HSOIC-8 DDA), 29.7 °C/W (TO-252 KVU);
- C_OUT ≥ 2.2 µF;
- load-step deviation −10 % for 0→500 mA and −2 % for 150→350 mA, with C_OUT 10 µF.

| Check | Value | Result |
|---|---|---|
| Peak load | ESP32-S3 Wi-Fi TX peaks to about 0.5 A **[VERIFY ESP32-S3 datasheet]**; average about 0.2–0.3 A | 500 mA rating is marginal at peak. Option: KVU (TO-252) and a bulk capacitor on 3V3 so ESP32 burst current is supplied by the capacitor. **[REVIEW]** |
| Dropout | Buck output 5.0 V − 0.575 V = 4.43 V ≥ 3.3 V | OK |
| Normal loss | (5.0 − 3.3) V × 0.3 A = 0.51 W → +15 K (KVU) / +21 K (DDA) | OK. Total board +0.4 W vs A5. |
| Buck high-side short (24 V into LDO) | (26.4 − 3.3) × 0.3 A = 6.9 W → reaches thermal shutdown and cycles | 3V3 stays regulated or turns off. **No overvoltage.** Safe. |
| **LDO pass element short (reviewer single fault)** | 3V3 rail = buck output, 5.0 V → **above** the ESP32 3.6 V absolute maximum | **Needs an independent cutoff (below)** |
| Recovery | LDO thermal cycling while the fault persists; normal once removed | — |

**Independent cutoff for a shorted LDO (new).**
- A TPS3700 comparator B (overvoltage on INB−) senses +3V3 through a divider with its trip set at about 3.50 V. Its OUTB pulls **BUCK_EN LOW**, which stops the 5 V buck. The 3V3 rail then decays.
- TPS3700 data: VDD 1.8–18 V, powered from the 5 V rail. VIT+ 396–404 mV. INB− leakage ±15 nA.
- Resulting trip window with 1 % resistors: about 3.43–3.57 V **[compute exactly in A7]**.

**Exposure analysis for a shorted LDO.**
- The 3V3 rail rises to the buck output with a slew set by the rail capacitance.
- The comparator plus BUCK_EN stop happens within about 20–30 µs (tPHL **[VERIFY]**). After that the buck output capacitors discharge into the load.
- The ESP32 is therefore exposed to up to 5 V for about the capacitor discharge time, which is milliseconds. That exceeds the ESP32 3.6 V absolute maximum.
- **Mitigation options [REVIEW]:**
  - (a) Buck set to 4.0 V instead of 5.0 V. This lowers the exposure level; dropout margin = 4.0 − 0.575 = 3.43 V ≥ 3.3 V, so it still works but is tight.
  - (b) Add a crowbar driven by the same comparator on the 3V3 rail, with the buck current limit (LMR51610 about 1 A peak) bounding the crowbar current. Note: the reviewer forbids assuming the TVS shorts; a controlled crowbar is a different, designed mechanism.
  - (c) Accept that the ESP32 may be damaged under this double condition. The outputs' safe state does not depend on the ESP32: logic unpowered, or a damaged MCU without valid KA pulses, leaves the outputs OFF. Argument: a damaged MCU producing correctly timed AC-coupled ARM pulses **and** commands **and** passing FW-A4-1 is not credible, but this is **not** proven.

**Status.** Option B is feasible in principle. CB-1 stays **OPEN** pending a reviewer decision between (a), (b) and (c), and the tPHL check at 3.3–5 V.

## ECO-3R rev 3 — FAULT conditioning (concept)

| Reviewer item | A6 answer |
|---|---|
| Stuck-HIGH FAULT | Proof-test candidate: TPS4H160 open-load diagnostics with outputs OFF (DIAG_EN = 1, IN = 0). An unloaded output (no coil) asserts FAULT for open load **[VERIFY SLVSCV8E §open-load in off-state]**. Installed outputs with coils give no FAULT, so the test applies at production (no load) and is not available in the field. Field coverage: none. **[REVIEW]** |
| Short-to-VS loses the diagnostic | The fault reads "no fault" for as long as the short exists. The driver's own protection stays active. Detection needs comparison against the readback: a channel commanded OFF but with OUT_RB = HIGH means short-to-VS on the output (a different fault). The FAULT-pin short itself cannot be distinguished from "no fault". **Accepted latent [REVIEW]**. |
| TCA9555 input protection | FLT_Lk to the TCA9555 #2 input goes through a 10k series resistor. The node is already zener-clamped to ≤ Vz max **[VERIFY ≤ 5.5 V]**, and the TCA9555 abs max is VCC + 0.5 V **[VERIFY]**. With Vz up to 4.9 V the TCA input could see 4.9 V > 3.8 V. The 10k limits the clamp current to < 0.2 mA. TCA9555 input clamp current rating **[VERIFY]**. |
| Proof-test feasibility | See stuck-HIGH: production only. |

## ECO-9R rev 3 — RS-485 protection (concept)

| Reviewer item | A6 answer |
|---|---|
| TBU trip-current limits | Use the TBU's min/max trip current. Normal bus current must be below I_trip,min **[VERIFY]**. Normal current in the worst case (two terminations plus bias, driver short-circuit current limit 250 mA) can exceed a 100 mA TBU → **the driver short-circuit case must not trip the TBU**, or it must be acceptable that it does. **[REVIEW]** |
| Sub-threshold faults | 24 V DC through bias only (termination OFF): 43 mA, sustained. A6 bias resistors are already 0805; 0.75–1 W needs ≥ 2010 size, or bias DNP by default. **Proposal:** bias DIP default OFF on every bus. THVD2410 fail-safe covers idle **[VERIFY]**. |
| Common-mode / differential | CM 48 V on A and B together → both TBUs block. DM 48 V A-to-B with termination ON → about 400 mA → trip. DM with termination OFF → no current path except the transceiver input (≤ ±70 V abs max). |
| Bias configuration | Default OFF (above). |
| Termination states | ON: covered. OFF: covered by the transceiver abs max. |
| TVS coordination | Inner TVS SMAJ30CA after the TBU, outer surge stage before it. Coordination needs the vendor TBU/TVS application data. |

V-7 remains **OPEN**.

## ECO-4C — open items carried

| Item | State |
|---|---|
| Negative external voltage on J_RB | OPEN (ER-4b). Option: LM74700 ideal-diode on OUT, or a series Schottky. |
| Divider-fault protection | 360k short → no UV function (latent, PT-08) |
| Backfeed | RoomBus field voltage present while 24V_IN is off → OUT > IN → TPS26600 reverse comparator blocks **[VERIFY with RTN = GND]** |
| Repeated short energy | Safety analysis §5: proposal to switch to circuit-breaker mode |
