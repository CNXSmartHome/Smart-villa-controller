# R8-SCH-C6-A7 candidate — Engineering analysis (response to the Independent A6 Review)

**Basis:** reviewer decision on HEAD `82cd18e`.
**Schematic:** A7 candidate (commit `5147b4d`). KiCad 10 ERC 0/0, netlist parity 0, B2B parity 72/72 (`reports/a7/`).

- **[VERIFY]** = a manufacturer min/max value is still missing.
- **[REVIEW]** = a reviewer decision is needed.
- Values marked "typ" are **typical only** and do not close any item.

## 1. ECO disposition A7

| Item | Reviewer A6 | A7 action | State |
|---|---|---|---|
| D-02 GSENSE | Accept with changes | §2 margins, contact current, transients and timing analysed. The detector is **not** claimed to always trip first. | OPEN (bench B-16) |
| D-05 seen-latches | Accept with changes | §3: start-up races, pre-SEEN faults, asynchronous timing, rail recovery; firmware diagnostics distinguish normal disarm from fault trip | OPEN (bench B-14) |
| ECO-4C circuit breaker | Accept as candidate | **Drawn:** MODE pin unconnected. §4 shows the numbers are estimates, not bounds. | Candidate |
| D-04a | Feasibility only | §5: new finding, opposing-drive contention lands in the undefined band for **both** encodings | Feasibility |
| ECO-5R option B + controlled crowbar | Select B for feasibility | §6 | Feasibility |
| PT-07 | Production test only | §7 latent / intermittent list; inhibit independence | Defined |
| SHLD | Conditional accept | §8 strategy | Proposal |
| ECO-3R | Correct TCA9555 limit | §9 | Concept |
| ECO-9R | Common-mode (CM) trip must be shown per state | §10 | Concept |
| ECO-7 | Bound repetitive stress under firmware malfunction | §11 | Analysed |
| REQ-T6-1 | 7.5 A loop-through not approved | J_PWR is marked "EVT: no loop-through — external distribution" in the schematic | Done (text) |
| Terminals / cost | Alternative suppliers, PCBA targets | `a7/R8_A7_TERMINAL_SUPPLIER_COMPARISON.md`, `calc/terminal_cost_a7_out.txt` | Comparison |
| Footprints | Load check independent of ERC | `reports/a7/FOOTPRINT_LOAD_CHECK_A7.md`: kicad-cli 7 load + SVG pass for 5 footprints | 5 done |
| STEP fit | Vendor CAD | **Blocked: waiting for the PO to provide STEP files** | OPEN |

## 2. D-02 ground integrity — margins, contact current, transients, timing

**ESP32-S3 data** (datasheet Table 5-4, 3.3 V, 25 °C):

| Parameter | Value |
|---|---|
| VOL | ≤ 0.1 × VDD (high-impedance load) |
| VOH | ≥ 0.8 × VDD |
| VIH / VIL | 0.75 / 0.25 × VDD |
| IOL | typ 28 mA at VOL = 0.495 V |
| IOH | typ 40 mA at VOH ≥ 2.64 V (PAD_DRIVER 3) |
| Wi-Fi TX peak | up to 340 mA |

Only 25 °C values were extracted. **Temperature-range values are [VERIFY].**

**Receiving inputs:** 74LVC, VIL 0.8 V and VIH 2.0 V, with 100k pull-downs. The load is effectively high-impedance, so VOL ≤ 0.33 V.

**Static margin with a ground offset Δ** (PCB B GND above PCB A GND):

| Level | Seen at PCB A | Limit | Margin at Δ = 0.404 V (detector max) |
|---|---|---|---|
| LOW | ≤ 0.33 + Δ | ≤ VIL 0.8 V | 0.8 − 0.734 = **66 mV** |
| HIGH | ≥ Δ + 0.8 × (3.3 − Δ) | ≥ VIH 2.0 V | ≥ 2.72 V → **0.72 V** |

**The LOW margin is only 66 mV at the detector's worst-case threshold, and the VOL value is from a 25 °C table.** The claim "the detector trips before GPIO levels become undefined" is therefore **withdrawn as a guarantee.** What can be said: for static offsets below about 0.47 V, the levels stay valid at 25 °C.

**Remaining contact current (partial ground loss).**
- PCB B's worst-case return current is about 0.34 A (Wi-Fi TX) plus about 0.05 A of logic.
- With only one of 33 GND contacts left, a 2.54 mm contact carrying 0.4 A is well within typical 3 A ratings. **The B2B MPN rating is [VERIFY].**
- DC offset is I × Rc. With Rc ≤ 20 mΩ (B2B MPN contact resistance [VERIFY]), that is ≤ 8 mV.
- Dynamic offset from inductance is L · di/dt ≈ 10 nH × (0.3 A / 1 µs) ≈ 3 mV [ESTIMATE].
- Result: partial ground loss down to one contact adds < 15 mV, small against the 66 mV static margin. **Acceptance of partial-contact loss still needs B-16** (measured contact R and Wi-Fi burst offset).

**Total ground loss — dynamic case and independent shutdown timing.**
- The offset rises at a rate set by PCB B's current and the parasitic path. It can cross the 0.8 V undefined boundary before the detector acts.
- Detector path: 1k/1nF filter (τ 1 µs) + TPS3700 tPHL (18 µs, specified at VDD 5 V; **3.3 V value [VERIFY]**) + 1G08/1G11 + SFL CLR + KA_CLR + monostable clear + AND gate.
- So the window of possibly undefined command levels is ≤ about 20–30 µs.
- Effect in that window: if the system is armed, an undefined LOW command can glitch an AND output HIGH, and the TPS4H160 IN sees a ≤ 30 µs pulse. Whether the driver turns its output on in < 30 µs is **[VERIFY SLVSCV8E turn-on delay]**.
- **Candidate mitigation (not drawn, [REVIEW]):** RC on each driver IN, using the existing 4.7k plus 4.7 nF (τ ≈ 22 µs; IN abs max fine). This needs a check against output response requirements.

## 3. D-05 seen-latches — verification by analysis

| Scenario | Behaviour | Bound |
|---|---|---|
| Power-up | SFL_OK = 0 → all latches held clear, DROPN = 1 → LATCH_OK = 1. No false trip. | — |
| Start-up race: latch CLR release vs first CLK | KA_EN1 can only rise after KA_CLR = 1, and KA_CLR = 1 needs SFL_OK = 1, which is the latch CLR release. Path: SFL_OK → 1G11 → 1G123 CLR → trigger edge → Q. The latch recovery time (1.2 ns) is satisfied if that path is > 1.2 ns. LVC t_pd minimums are not specified **[VERIFY]**, but the path includes an AC-coupled trigger edge that firmware generates ≥ 1 ms later (FW-A5-1). Rails: RAIL_OK rises ≥ 0.75 ms (tD min) after the rail, far later. | Recovery met by ms ordering; the ns case relies on the firmware 1 ms rule plus gate delays |
| Pre-SEEN fault: rail never becomes valid | No CLK → latch stays clear → no trip from the latch. But EN_x = KA_EN1 · RAIL_OK_x = 0, so outputs never enable; firmware reports RAIL_OK_x = 0 after the blanking window. | Safe (no output) |
| Pre-SEEN fault: rail valid but glitches before CLK settles | The clock edge happens when RAIL_OK first rises (after a 2G14 Schmitt stage). A later drop is caught. A glitch faster than the Schmitt or flip-flop minimum pulse (≥ 2.7 ns tw) may set or miss the latch; a later real drop still trips once seen. | — |
| KA_EN1 monostable fails stuck HIGH before seen | Latch K is set on its first rising edge only. If KA_EN1 was HIGH before SFL_OK rose (impossible: KA_CLR clears the monostable), no edge. | Prevented by KA_CLR |
| Asynchronous: CLK edge within the setup/hold window of CLR release | Metastability resolves to Q = 0 (DROPN = 1, the "not seen" state: loss not detected until the next edge) or Q = 1. Either way outputs follow EN_x. **Risk:** a missed latch means a later loss is not latched (D-05 regain possible). Probability is very low because the ms ordering puts the edges ≥ 0.75 ms apart. | Residual, listed |
| Local rail drop and recovery after seen | Trip; outputs need re-arm. | Closed by design |
| Firmware diagnostics | Normal disarm: firmware stopped KA_ARM itself, then reads LATCH_OK = 0 with RAIL_OK_A/B = 1 and GND_OK = 1 → logs "DISARM" (not a fault). Fault: LATCH_OK = 0 while firmware still pulsing, or RAIL_OK_x = 0, or GND_OK = 0, or OUT_FAULT_N = 0 → logs "TRIP" plus cause. | FW-A7-1 |

## 4. ECO-4C circuit-breaker mode (drawn as candidate)

**TPS26600 data** (TPS2660x datasheet):

| Parameter | Value |
|---|---|
| tCB(dly) | 4 ms — single listed value, **no min/max** |
| tCBretry(dly) | 540 ms |
| I(FASTRIP) | 1.87 × I(OL) + 0.015 A, fast-trip delay 250 ns |
| I(OL) | ≈ 12/R(ILIM) kΩ; 12k row gives 0.95 / 1 / 1.05 A (±5 %) |

During the timer, current is **not** limited to I(OL); anything below fast-trip is allowed to flow.

| Case | Estimate | Guaranteed? |
|---|---|---|
| Hard short (I > fast-trip) | Off after 250 ns (typ) → < 1 mJ; then retry after 540 ms | **No** (typ only) |
| Soft overload I(OL) < I < I(FASTRIP) | I up to 1.87 × 1.26 + 0.015 ≈ 2.37 A for tCB ≈ 4 ms. Worst P ≈ 26.4 V × 2.37 A = 62.6 W → **0.25 J/event**, average 0.25/0.544 ≈ **0.46 W** | **No** (tCB has no max; T(TSD) is typ only) |
| RoomBus wiring and contacts | Up to 2.37 A for 4 ms every 544 ms | Within 8 A contact rating; wire per installation guide |
| Comparison: current-limit mode (A6) | 1.26 A continuous until TSD (typ 157 °C, above 150 °C abs max), retry 512 ms | No |

Neither mode has a fully bounded energy figure in the datasheet. Circuit-breaker mode limits **time** (if tCB is confirmed); current-limit mode limits **current**.

**Request: TI data or bench B-17** to measure tCB spread and fast-trip behaviour. MODE open stays a candidate.

## 5. D-04a — complementary command encoding: feasibility comparison

**GPIO banks.** The ESP32-S3 GPIO_OUT register covers GPIO0–31 and GPIO_OUT1 covers GPIO32–48 **[VERIFY TRM]**.
- Current mapping: OUT1–4 = GPIO4–7 (bank 0), OUT5 = GPIO47 and OUT6 = GPIO36 (bank 1).
- **A single atomic write of all six commands is not possible in A6/A7.** FW-A6-5 is therefore re-scoped: atomic per bank, and every complementary pair must sit in one bank.

**Free GPIOs.** Module pins 16 and 26 = GPIO46 and GPIO45. Both are strapping pins with a weak pull-down.
- GPIO45 = 1 at reset selects the 1.8 V flash supply → **must never be pulled HIGH at reset.**
- GPIO46 takes part in boot mode with GPIO0.
- Usable as command-complement outputs only with external pull-downs, and only if a HIGH at reset is impossible.

| Criterion | (a) Complementary pairs | (b) Single parity line PAR = XOR(CMD1..6) | (c) A6 baseline (guards + layout + readback) |
|---|---|---|---|
| GPIOs needed | +6 | +1 | 0 |
| Where from | GPIO45, GPIO46, UART0 TX/RX + WATER1/2 → TCA9555 (**pulse-counting equivalence not shown, reviewer forbids for now**) | GPIO46 | — |
| B2B | 2×42 = 106.7 mm on a 107.3 mm board → **does not fit**; would need 2.0 mm pitch or two connectors | 2×37 = 94 mm, fits | 2×36 |
| Logic | 6 × XNOR + 6 inverters + invalid OR tree into the SFL path | 74LVC86 tree + 1G86, compared against the received CMDs | — |
| Short between two CMD lines at **different** logic levels | Detected **only if** both receiving gates resolve the node to a definite level | Same limitation | Readback only |
| **Opposing-drive node voltage** (from ESP32 typ drive: R_up ≈ (3.3 − 2.64)/40 mA ≈ 16.5 Ω, R_down ≈ 0.495/28 mA ≈ 17.7 Ω) | Node ≈ 3.3 × 17.7/(16.5 + 17.7) ≈ **1.7 V** → inside the LVC undefined band (0.8–2.0 V). The AND gate and the checker gate may resolve differently. **Not guaranteed to detect.** Values are typical only. | Same | — |
| Short between two CMD lines at the **same** level | Masked until the levels differ, then as above | Same | — |
| Transient on a pair transition | One register write: skew of ns; VALID = CMD · NOT CMD_N is glitch-free in both edge orders; invalid detector needs about 10 µs filter | — | — |
| Unintended activation risk added | Filter delay ≤ 10 µs before invalid → trip | — | — |

**Conclusion.** Both encodings depend on the receiving logic resolving a contended node that sits mid-band. That makes them **detection with uncertain coverage, not prevention.**

The physics-level options to make contention resolvable are not proposed yet:
- asymmetric series resistors so the node lands in a defined band;
- window comparators on each line.

**Recommendation for review:**
- keep the guarded B2B and layout rule LR-3 as the prevention measure;
- consider option (b), parity, as a cheap additional detector with stated coverage limits;
- do not finalize (a) in A8 unless the reviewer requires full coverage, which then also needs a defined-level contention design.

## 6. ECO-5R option B + independent controlled crowbar (feasibility)

**Fault cases**
- Buck high-side short → 24 V on the LDO input (TPS7B86 rated to 40 V) → regulated, LDO thermal cycling. No overvoltage.
- LDO pass-element short (single fault) → +3V3 rises to the buck output (5.0 V).

**Proposed architecture**
1. **Fast clamp (primary, analog).** A precision shunt regulator (TLV431 class, reference ±0.5 %) drives a power N-MOSFET from +3V3 to GND, clamp setpoint 3.50 V.
   - Response is analog, sub-µs **[VERIFY loop stability, sizing]**.
   - It must sink the buck's maximum output current. LMR51610 high-side current limit **[VERIFY, about 1.5 A class]**.
   - Dissipation 3.5 V × 1.5 A ≈ 5 W until the cutoff acts (≤ about 1 ms) → ≤ 5 mJ. Fits a SOT-23 / DFN MOSFET pulse SOA **[VERIFY]**.
2. **Independent cutoff (secondary).** A TPS3700 OV comparator on +3V3 (VIT+ 396–404 mV through a divider, separate reference from the TLV431) pulls BUCK_EN LOW and **latches the crowbar ON** (SCR or a latched MOSFET) until 24 V is cycled.
3. **Capacitor energy.** Buck output capacitance about 44 µF at 5 V discharging into the clamp: ½ C (5² − 3.5²) ≈ 0.28 mJ. Negligible.
4. **Dynamic overshoot.** Set by clamp response versus the LDO-short slew. **Bench B-18** is needed. Simulation is not evidence (reviewer A3 rule).

**Crowbar failure modes**

| Failure | Result |
|---|---|
| Clamp open | Falls back to cutoff, with exposure equal to the TPS3700 delay — single-fault-plus-fault case |
| Clamp short | +3V3 collapses → safe (loss of function) |
| TPS3700 fail | Clamp still limits |
| Both fail | Double fault |

**Independence.** Separate references, separate sense dividers, and separate actuation (shunt vs EN).

**Rejected per reviewer:** 4 V buck alone; "MCU damage leads to safe state".

## 7. PT-07 (production test only)

**Inhibit independence.** During the test, outputs are held off by:
1. KA_KILL_N = LOW → KA_CLR = 0;
2. SFL not set → KA_CLR = 0 (independent of 1);
3. rail switches OFF because KA_EN2 = 0.

Inhibits 1 and 2 share the KA_CLR gate (1G11). **That gate is a common point** → a stuck-HIGH KA_CLR defeats both. The rail-switch inhibit also depends on the monostables being clear.

**Mitigation.** The production test runs with the jig holding 24V_RAIL off (outputs physically unpowered). That is an independent inhibit, and PT-07 is defined that way.

**Not covered:**
- intermittent shorts that are not present during the test;
- shorts that appear after production (field);
- in-module shorts that only conduct when warm.

These remain latent in the field. Field coverage stays at readback detection only.

## 8. Shield (SHLD) termination and EMC strategy (proposal)

- **At the device:** shield continuity uses the PTDA second connection (in/out). It is not bonded to logic GND on the PCB.
- **At one point per bus segment** (the RCU / RoomBus master end): shield bonded to the protective earth / DIN-rail cabinet earth bar through the cabinet's shield clamp. That bond is outside the device.
- **Optional on the PCB, DNP by default:** a high-voltage 1 nF / 2 kV capacitor plus a 1 MΩ resistor from SHLD to GND. This gives RF bonding without a DC loop. It needs a pad on PCB A.
- **EMC tests** (when allowed): IEC 61000-4-4 / -4-5 on bus ports with the shield bonded at one end only.

The installation instruction must state single-point shield bonding.

## 9. ECO-3R correction

The reviewer pointed out that the TCA9555 input absolute maximum is **6 V**, not VCC + 0.5 V. The A6 statement is corrected.
- With the zener clamp, the FLT_Lk node is ≤ Vz max (BZT52C4V7: ≤ 4.9 V at the datasheet test current **[VERIFY]**), which is < 6 V. It is within the absolute maximum in both the powered and the unpowered state.
- TCA9555 input leakage, powered and unpowered **[VERIFY datasheet]**: the 10k series resistor plus 47k pull-up through the Schottky define the level. Powered: leakage ≤ 1 µA × 10k gives a negligible shift.
- **Production proof test:** open-load diagnostics with no coil connected. Field: none.

## 10. ECO-9R per-state trip demonstration (concept)

Trip needs a current path. A path to ground at the miswired voltage exists only through:
- the inner TVS (SMAJ30CA, conducts above about 33 V);
- the bias network (if ON);
- the transceiver input (≥ 96 kΩ class, µA).

| Fault | Term OFF, bias OFF | Term ON, bias OFF | Bias ON |
|---|---|---|---|
| DM 24 V | Transceiver only → **no trip**; 24 V ≤ ±70 V abs max (OK) | 200 mA → trip if I_trip,min < 200 mA **[VERIFY]** | +43 mA via bias |
| DM 48 V | No trip; 48 V ≤ 70 V abs max (OK); outside the recommended range | 400 mA → trip | — |
| CM 24 V (both lines) | No path except transceiver → **no trip**; ≤ 25 V recommended range — 26.4 V at +10 % is outside recommended, inside abs max | Same (termination is DM only) | Bias leg to GND: 24 V / 560 Ω = 43 mA → may not trip; bias resistor 1 W → **bias OFF default required** |
| CM 48 V | Inner TVS conducts above about 33 V → current limited only by the TBU → trips **if the TVS current ≥ I_trip** (it will be, unless the source impedance is high) | Same | Same |

Driver short-circuit-induced trip: accepted only with proven recovery. TBU reset requires the voltage across it to fall below V_reset **[VERIFY]**. Bus traffic resumes after recovery. Firmware reports a bus fault.

## 11. ECO-7 repetitive stress under firmware malfunction (hardware-bounded)

The fastest possible full arm/disarm cycle is bounded by hardware, without relying on firmware:
- a fresh FLT_REL edge is needed each cycle; the RC filter (τ min 0.89 ms) needs ≥ about 1.2 τ high and low → ≥ about 2 ms;
- the rail must turn off before a new full ramp; the gate turn-off τ is about 10.2 ms (+10 %), so reaching |Vth| takes 15.6–27.9 ms;
- a partial re-ramp from a not-yet-off rail has less energy.

**Worst case:** one full ramp (≤ 3.31 mJ) per ≥ 15.6 ms → ≤ 0.21 W average in the SO-8. That is thermally acceptable (+13–19 K at 60–90 K/W RθJA). Each pulse stays inside the 1 ms SOA envelope (A5 calculation).

**Hardware-bounded result: ≤ 0.21 W.** Not dependent on FW-A5-5.
