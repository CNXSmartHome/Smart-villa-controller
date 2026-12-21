# R8-SCH-C6-A6 candidate — Safety analysis: B2B / ground-loss FMEA, D-items, REQ-RB-1, D-04 evaluation, PT-07

**Basis:** Independent A5 Review (HEAD `292e16a`).
**Schematic:** A6 candidate (commit `0fef3b0`). KiCad 10 ERC 0/0; netlist parity 0; B2B 72/72.

Nothing in this document is closed by CAD. Items marked **[VERIFY]** still need manufacturer min/max data. Items marked **[REVIEW]** need a reviewer decision.

## 1. Correction to A5 (D-02)

The A5 FMEA said that if every GND pin opens but the PRES pins stay intact, "ground is still present through 2 pins". **That was wrong, and it is withdrawn.**

On PCB A, the PRES pins end at 100k pull-ups and LVC logic inputs. They carry no return current, so they are not a power-ground return path. The reviewer is correct.

## 2. Loss of all power-ground contacts (D-02 revised)

**What happens physically.** PCB B draws about 0.1–0.3 A from +3V3, which comes from PCB A through pins 63/64. With every GND contact open, that current must return through parasitic paths:
- the ESD/clamp diodes of PCB B inputs that are driven LOW by PCB A;
- the substrate diodes of the THVD2410 / ESP32 pins;
- the I²C lines with their pull-ups.

Each of these paths has a diode drop, so PCB B ground floats **above** PCB A ground.

How large the offset gets is **not bounded by datasheets**. It depends on which lines are LOW and on the diode currents. It can be anything from about 0.3 V to more than 1 V.

**Effects on PCB A logic as the offset rises** (LVC levels: VIH 2.0 V, VIL 0.8 V):

| PCB B GND offset | PCB B LOW seen at PCB A | PCB B HIGH seen at PCB A | Presence pins (tied to PCB B GND) | Result without a detector |
|---|---|---|---|---|
| < 0.8 V | Valid LOW (≤ VIL) | 3.3 V, since PCB B VDD is the PCB A rail | Read LOW = "present" | Logic still correct |
| 0.8–2.0 V | **Undefined** | 3.3 V | Undefined | **Commands undefined → unsafe** |
| > 2.0 V | Reads HIGH | 3.3 V | HIGH = absent → CPU_PRESENT = 0 | Safe (inhibited) |

The 0.8–2.0 V band is the hazard: a "LOW" command could read HIGH while presence still reads "present". That is the false-presence case the reviewer raised.

**A6 independent ground-integrity detector**
- **GSENSE** is a Kelvin tap of PCB B GND at the ESP32 module. It uses its own B2B pin 5; every adjacent and diagonal position is NC.
- On PCB A, GSENSE has a 1M pull-up and a 1k/1nF filter, and feeds the overvoltage comparator (INB−) of a **TPS3700**.

TPS3700 data used:

| Parameter | Value |
|---|---|
| VIT+ (min / typ / max) | 396 / 400 / 404 mV |
| Hysteresis (typ / max) | 5.5 mV / 12 mV |
| INB− input leakage | ±15 nA |
| OUTB | Open-drain |
| tPHL | 18 µs, specified at VDD 5 V and 10 mV overdrive (**[VERIFY at 3.3 V]**) |
| Behaviour below V(POR) | Outputs high-impedance |

- GND_OK = OUTB, so a ground offset above 0.404 V pulls GND_OK LOW.
- **CPU_PRESENT = NOR(PRES1_N, PRES2_N) · GND_OK** feeds PWR_OK. That clears the SFL and KA_CLR.

**The coverage argument.** The detector trips at ≤ 0.404 V. That is below the 0.8 V point where PCB B LOW levels stop being valid, a margin of ≥ 0.396 V. So the logic is inhibited before any command level becomes ambiguous.

Other cases:
- PCB B absent → GSENSE is pulled to 3.3 V → GND_OK = 0.
- GSENSE contact open → same as absent → safe.
- Detector response is about 1 µs (filter) plus tPHL plus logic. **Bound at 3.3 V is OPEN.**

**Single faults of the detector (latent)**

| Fault | Effect | Coverage |
|---|---|---|
| GSENSE shorted to GND on PCB A (trace) | Detector blind; needs a second fault (total ground loss) | PT-11: jig lifts GSENSE by 0.5 V through a TP → GND_OK must go 0 |
| TPS3700 OUTB stuck high-Z | Detector blind | PT-11 |
| 1M pull-up open | Absent board no longer flagged by GSENSE; PRES pins still flag it | PT-03 |
| GSENSE contact intermittent | Nuisance trip only (safe) | — |

**Residual [REVIEW].** The detector proves that PCB B ground is within 0.4 V of PCB A ground at the ESP32 tap. It does not prove that every individual GND contact is intact. A partial ground loss with offset below 0.4 V leaves the logic valid.

## 3. D-01 (accepted with changes): validation items

- **Negative trigger transient.** On an ARM falling edge, KA_TRG goes to about −3.3 V. The 1k limits the B-input clamp current to ≤ 2.8 mA, against an IIK limit of −50 mA. The TI abs-max footnote wording is **[VERIFY]**.
- **CLR-trigger ordering.** See `calc/ka_trigger_a5_out.txt`, RESULT 4. The CLR-trigger window after an ARM rising edge is ≤ 157 µs.
- **Off-connector ARM↔KILL short.** Still **OPEN**. Mitigation is layout rule LR-3 plus PT-07 (revised, §7).

## 4. D-05 (accepted with changes): no automatic regain

The A6 design adds three "seen" latches (74LVC1G74):
- **K** for KA_EN1;
- **A** for RAIL_OK_A;
- **B** for RAIL_OK_B (SVC-200 only).

How they work:
- Each latch is clocked when its signal first goes valid. Rail signals pass through a Schmitt 74LVC2G14 pair first, because the open-drain RAIL_OK edge is too slow for the flip-flop's 10 ns/V input-transition limit.
- Each latch is cleared only by SFL_OK = 0.
- DROPN_x = Q̄_x OR signal_x.
- LATCH_OK = AND of all three, and it enters SFL_CLR_N **without blanking**.

**Result.** Once a rail or KA_EN1 has been valid in the current armed session, any loss of it — fault, keep-alive lapse, or a rail dip below the supervisor threshold for ≥ 20 µs — clears the SFL. Outputs cannot come back until there is a fresh FLT_REL edge and the FW-A4-1 sequence has run.

This also closes the A5 residuals:
- A rail dip inside the blanking window (A5 R-D05-3) now trips once the rail has been seen valid.
- An MS1 lapse followed by restarted ARM pulses (A5: automatic restore) now trips.

**Consequence for firmware.** A normal disarm (stopping KA pulses) now also clears the SFL. **Every re-enable therefore requires FW-A4-1.** This is intended.

Still OPEN:

| Item | What is needed |
|---|---|
| Contactor drop-out < 17.39 V (R-D05-1) | CHINT data |
| Supervisor timing | Guaranteed values: tD 0.75–1.75 ms (CT = 100 pF) and SENSE pulse width 20 µs are table values; propagation delay **[VERIFY]** |
| Latch clock edge timing vs SFL_OK release | Recovery 1.2 ns is satisfied by ms-scale ordering; to be proven on the bench (B-14) |

## 5. REQ-RB-1 (accepted with conditions): alignment

- **Schematic.** RoomBus power is switched only by the eFuse: UVLO comparator plus the current limit. It does not depend on SFL, CPU, KA or 3V3. This matches REQ-RB-1.
- **Coil outputs reach their safe state independently.** They are switched off by the AND gating, the driver IN pins and rail switches A/B, with no dependence on RoomBus.
- **External actuators (SVC-X4 and later modules).** These must have their own hardware inhibit, local watchdog, T_COMM timeout and explicit re-arm. That is already in X4 spec §4; FW-A6-6 restates it.

**Sustained short and auto-retry energy (ECO-4C condition)**
- MODE is tied to GND, which gives active current limiting with auto-retry (TPS2660x Table 1).
- R_ILIM is 10k. Scaling the datasheet points (12k → 0.95–1.05 A) gives I_OL ≈ 1.14–1.26 A **[VERIFY scaling formula min/max]**.
- With a hard short, the FET dissipates about V_IN × I_OL ≈ 26.4 V × 1.26 A ≈ 33 W until thermal shutdown. It retries 512 ms after Tj < T(TSD) − 10 °C.
- **Problem:** T(TSD) = 157 °C is a **typical value only**, and it is above the 150 °C absolute-maximum Tj. Per-cycle energy and average power therefore cannot be bounded from the datasheet.
- **Proposed change for review:** MODE open → electronic circuit breaker with auto-retry on TPS26600. The FET then turns off after tCB(dly) = 4 ms, or at fast-trip (1.87 × I_OL + 15 mA, 250 ns). Retry is 540 ms later.
  - Energy per event ≤ 26.4 V × I × 4 ms. For I ≤ fast-trip ≈ 2.37 A that is ≤ 0.25 J.
  - Average ≤ 0.25 J / 0.54 s ≈ 0.46 W.
  - This is timer-bounded rather than thermal-bounded. tCB has no min/max in the extract **[VERIFY]**.
  - **Not drawn yet.** It needs reviewer acceptance.

## 6. D-04 — complementary command encoding: evaluation

| Option | Prevents CMD↔CMD single fault? | Cost |
|---|---|---|
| A5 baseline: guarded B2B, layout rule LR-3, readback | At the connector yes; on pads, traces or in the module **no** (readback is detection only, not prevention) | 0 |
| **D-04a: complementary pairs** OUTx_CMD / OUTx_CMD_N, decoded on PCB A as VALID_x = CMD · NOT(CMD_N); INVALID_x = NOT(CMD XOR CMD_N) → into the SFL CLR path (latching) | **Yes** for shorts between any two command lines: any short forces at least one pair to equal levels → invalid → SFL cleared and latched. Stuck-at faults on one line give invalid or OFF. | 6 GPIOs (2 free module pins 16/26 **[VERIFY strap/IO restrictions]** + WATER1/2 moved to TCA #2 inputs + UART0 console lines freed; service via USB-Serial/JTAG on pins 13/14), 6 more guarded B2B pins (→ 2×42), 3 × 74LVC2G86 + 6 inverter/AND stages, about +$1.2 BOM |
| D-04b: serial command frame with CRC to a latch | Yes, but it re-introduces stored commands (stale-command risk, reviewer A3/A4) | — rejected |

**Detail of D-04a.**
- Each pair must be complementary at every moment. An equal state lasting longer than a short filter (RC about 10 µs, to absorb GPIO skew during transitions) counts as invalid.
- A transition must use one atomic register write (FW: the ESP32 GPIO OUT_W1TS/W1TC registers, both bits written in the same cycle).

**Coverage gap of D-04a.** A short between OUTx_CMD and OUTx_CMD_N of the same channel gives an equal pair, which is detected as invalid, so this case is also covered.

**Recommendation:** adopt D-04a in A7, subject to reviewer acceptance of the GPIO re-allocation. **Not drawn in A6**, because it moves the water-meter inputs and the UART console. Those are PO-visible functional changes.

## 7. PT-07 revised (reviewer Group D)

The A5 version relied only on ESP32 GPIO readback. The revised method:

1. **Observation at the receiving PCB.** Each command line is observed on PCB A: through EN-gated test points by the production jig, and in the field through the AND outputs, via IN_ANY and the per-channel driver inputs to the readback chain.
2. **Firmware drive window.** Firmware drives one line HIGH, the others LOW, with outputs held off by three independent means:
   - KA_KILL_N = LOW → KA_CLR = 0 → KA_EN1 = 0 → EN_A/EN_B = 0 → AND outputs = 0;
   - the SFL is not set, so the KA monostables are held clear;
   - rail switches A/B are OFF.

   **No output can activate during the test, even with a single additional fault.** Two of the three inhibits remain.
3. **Opposing drive.** ESP32 GPIO drive is up to about 40 mA at drive strength 3 **[VERIFY]**. A hard short between a HIGH and a LOW line settles near mid-rail with up to about 80 mA of contention for the test duration. The test pulse is limited to ≤ 100 µs at drive strength 0 (≈ 5 mA) **[VERIFY]**, which avoids stress.
4. **Detection criterion.** Pattern mismatch on either side → refuse to arm (HW_LINE_SHORT).
5. **Feasibility note.** At the receiving side, the AND gate inputs (CMD lines) are not directly readable by the MCU unless the AND gate passes them. With EN = 0 they do not. Field-side observation therefore needs a readback path that does not pass through the AND gate.
   - **Proposal A7:** TCA9555 #2 P14/P15 plus one more expander input port per CMD, or a 74LVC 8-bit input buffer read over I²C.
   - **[REVIEW]** whether production-jig-only coverage is acceptable for A6.
