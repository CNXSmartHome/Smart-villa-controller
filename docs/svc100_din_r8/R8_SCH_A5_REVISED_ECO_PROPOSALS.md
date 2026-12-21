# R8 A5 — Revised ECO proposals (response to the A4 review)

| ECO | A5 state | In schematic? |
|---|---|---|
| ECO-4C | Revised; drawn as the A5 candidate (reviewer said "REVISE REQUIRED") | Yes. It is not accepted until reviewed. |
| ECO-3R rev 2 | Concept only | No |
| ECO-5R rev 2 | Concept only | No |
| ECO-9R rev 2 | Concept only | No |

**[VERIFY]** marks a value that still needs a manufacturer min/max figure.

---

## ECO-4C — RoomBus eFuse enable through the UVLO comparator (replaces ECO-4B)

**Reviewer objections to 4B:**
- The SHDN internal source current and the ramp behaviour are not bounded.
- Resistor shorts, the undefined PG state, backfeed, negative RoomBus voltage and the required RoomBus shutdown behaviour were not covered.

**4C design**
- **Divider.** 24V_RAIL → 360k 1 % → RB_UVLO → 2 × 47k 1 % in parallel → GND.
- **Datasheet bounds used** (TPS2660x, Tj −40…125 °C):

  | Parameter | Min | Typ | Max |
  |---|---|---|---|
  | V(UVLOR), rising | 1.175 V | 1.19 V | 1.225 V |
  | V(UVLOF), falling | 1.08 V | 1.1 V | 1.125 V |
  | I(UVLO) leakage, 0–60 V | −100 nA | 0 | +100 nA |

  UVLO turn-off delay is 10 µs. Every number above is a datasheet min/max; no typical values or unbounded currents are used.
- **Resulting RoomBus thresholds** (1.5 % resistor allowance, `calc/eco4c_uvlo_out.txt`):
  - Rising 18.61–20.60 V. ON is guaranteed at the 21.6 V minimum supply, with 1.0 V margin.
  - Falling 17.10–18.92 V.
- **SHDN.** No control connection; the internal pull-up enables it. The datasheet minimum open-circuit voltage is 2.0 V, above the 1 V enable requirement. The pin is brought to a test point only. SHDN current no longer matters for correct OFF behaviour.
- **What was removed.** There is no PG_24V, 3V3 or firmware path into the eFuse. That removes the old failure modes: undefined PG at VDD < 0.8 V, 3V3 backfeed through SHDN, and logic-supply ramp dependency.

**Single faults**

| Fault | Result | Safe? |
|---|---|---|
| 360k open | UVLO = 0 → OFF | yes (loss of RoomBus) |
| 360k short | UVLO = 24V_RAIL (abs max 62 V OK) → ON whenever IN is within operating range → no RoomBus UV | latent, not an output hazard; PT-08 |
| One 47k open | Rising threshold about halves (about 10.3 V nominal) | degraded UV; PT-08 |
| 47k short | OFF | yes |
| Both 47k open | Same as 360k short | PT-08 |
| UVLO pin leakage at max | Included in the threshold calculation | — |

**Negative RoomBus voltage**
- The eFuse reverse comparator turns the FET off at V(IN) − V(OUT) < −15 to −5 mV, within 1.5 µs typical.
- Driving 24V_RB negative from outside (field miswire) puts OUT below GND. OUT pin abs max to RTN is −0.3 V. RTN is tied to GND (A3 decision, noted as open).
- A negative field voltage on J_RB therefore needs a series or clamp element: SMBJ33A reverse conduction clamps about −1 V at high current, which exceeds −0.3 V.
- **ER-4b stays OPEN.** Option: a series Schottky in OUT, at a cost of 0.4 V × 1.2 A ≈ 0.5 W, or an ideal diode LM74700. Needs review.

**Required shutdown behaviour.** Follows REQ-RB-1 (see `R8_SCH_A5_FMEA.md` D-03). It is not approved yet.

---

## ECO-3R rev 2 — Driver FAULT conditioning with individual diagnostics (concept)

The reviewer accepted the logic-AND concept and asked to keep individual diagnostics and to resolve:
- stuck-HIGH;
- short to VS;
- ground loss;
- power-off detection.

**Topology per driver k (two on SVC-200)**
- Driver FAULT → 4.7k → FLT_Lk.
- FLT_Lk is clamped by a BZT52C4V7S to GND **[VERIFY Vz min/max at 0.1–5 mA]**.
- FLT_Lk is pulled up with 47k from +3V3 through a BAT54 Schottky, cathode toward the node. This blocks node-to-3V3 backfeed.
- A 1k series resistor feeds the 74LVC1G08 inputs. These have Ioff, so the 1k limits current when the zener forward-clamps at about −0.8 V.
- OUT_FAULT_N = AND(FLT_L1, FLT_L2).
- FLT_L1 and FLT_L2 also go to TCA #2 spare inputs. The A5 schematic uses P12/P13 for RAIL_OK, so P14/P15 are left for this. This keeps individual diagnostics.

**Fault cases**

| Fault | Argument | Result |
|---|---|---|
| Stuck HIGH (driver FAULT open-drain never pulls) | Latent. Detected only by proof test PT-02b. The TPS4H160 cannot be forced to assert FAULT without a load fault. | Options: (a) DIAG_EN toggled so FAULT reflects diagnostic state **[VERIFY SLVSCV8E: does DIAG_EN = 0 force FAULT high-Z?]**; (b) an open-load test with outputs OFF (TPS4H160 off-state open-load detection) **[VERIFY]** |
| Short to VS (24 V) | 4.7k limits current to about 4.1 mA. The zener holds the node at ≤ Vz max **[VERIFY ≤ 5.5 V for LVC]** | The node reads HIGH = "no fault". Latent: the fault indication is lost while the short persists. PT-02b detects it. |
| Driver ground loss | The TPS4H160 shuts its outputs (SLVSCV8E). The FAULT pin level is unspecified. | Outputs are OFF, so this is safe. The diagnostic indication is unknown. |
| PCB A 3V3 power-off | The Schottky blocks; the LVC inputs have Ioff; there is no backfeed; all logic is off | Safe |

Not incorporated. Revised focused review requested.

---

## ECO-5R rev 2 — Independent 3V3 overvoltage protection (concept)

The reviewer rejected TPS25947/TPS2595x because they cannot be exposed directly to a 24 V fault.

**Fault model.** LMR51610 high-side switch shorted. The 3V3 node then rises toward 24V_BUCK (24 V), fed through the 0466.500 fuse (0.5 A, I²t 0.006 A²s). The protection must not assume that the fuse opens or that the TVS shorts.

**Candidate architecture A — high-voltage switch controller.** A controller with VIN ≥ 60 V and an accurate OV comparator (LM74502H / LM74800 class **[VERIFY: OV threshold accuracy, response time, VIN operating at 3.3–24 V, gate-drive availability at a 3.3 V source]**) drives back-to-back N-FETs rated ≥ 30 V between the buck output and +3V3.
- The controller is supplied from the 24 V side, so it stays powered during the fault.
- OV threshold ≤ 3.50 V. Response must be fast enough that +3V3 stays ≤ 3.6 V given the output capacitance and the fault slew. Needed: dV/dt of the buck output under an HS short versus controller delay, plus the 3V3 rail capacitance.

**Candidate architecture B — linear post-regulator.** A second stage: buck set to 5 V, then a 60 V-tolerant LDO (TPS7A2 class is not 60 V; e.g. TPS7B81 class, 40 V **[VERIFY]**) set to 3.3 V.
- A buck HS short then puts ≤ 24 V on the LDO input, within its rating, and the LDO keeps regulating 3.3 V.
- The overvoltage hazard is converted into a thermal one: (24 − 3.3) V × load about 0.3 A ≈ 6 W. The LDO must then current- or thermal-limit **[VERIFY thermal shutdown behaviour]**, and the downstream safe state follows from loss of 3V3 (logic off, driver IN pulled down).
- Cost: efficiency (+0.3 W at normal load) and one more part.

**For both architectures, still to prove:**
- dynamic overshoot;
- threshold tolerance;
- safe state downstream: logic unpowered gives outputs OFF (A4 analysis);
- the single fault of the protection element itself (switch shorted plus buck short is a double fault).

CB-1 remains OPEN. Recommendation for review: **B** (no fast comparator race).

---

## ECO-9R rev 2 — RS-485 line protection (concept)

Items the reviewer asked to resolve, and the proposed answer:

| Item | Proposal |
|---|---|
| **Faults below the TBU trip threshold** | 24 V with termination OFF: the only path is the 560 Ω bias network (if ON). Current is 43 mA < TBU trip (≥ 100 mA min) and the 0603 bias resistor would dissipate about 1 W. **Change: bias resistors to 2× 0805 in series per leg, or bias DNP by default.** The THVD2410 has internal fail-safe, so bias is optional **[VERIFY THVD2410 fail-safe spec at open/short/idle]**. With bias OFF and termination OFF, a 24 V or 48 V DC miswire sees only the transceiver input: within ±70 V abs max but above the recommended −25…25 V → **48 V needs the TBU to block → it cannot, because the current is below trip.** → A clamp is required inside the TBU at about 30 V (SMAJ30CA). Its current at 48 V is then set by the TBU, so it trips and blocks. |
| **Termination OFF** | Covered by the above. |
| **Termination ON (120 Ω) at 48 V** | 400 mA > trip → TBU blocks within µs. 120 Ω pulse energy is negligible **[VERIFY TBU trip time and the 120 Ω pulse rating]**. |
| **Bias current** | See the first row: high-power bias or DNP. Decision: PO and firmware (idle-state handling). |
| **TBU reset behaviour** | The TBU stays blocked until the voltage across it falls below V_reset **[VERIFY]**. A sustained miswire therefore stays blocked; it recovers when the miswire is removed. No firmware action is needed. Firmware sees a bus failure and reports it. |
| **DC rating** | TBU Vimp must be ≥ 52.8 V + margin and the continuous blocking rating ≥ 52.8 V **[VERIFY part; candidate Bourns TBU-CA085-300 class]**. |
| **TVS energy coordination** | Outer stage GDT or high-voltage TVS (surge) → TBU (DC block) → inner SMAJ30CA (fast clamp ≤ 48 V at the post-TBU let-through). The inner TVS must not conduct continuously at 25 V: SMAJ30CA standoff is 30 V. The 48 V case has 0 continuous current because the TBU is blocked. **[VERIFY coordination with the vendor application note.]** |

V-7 remains OPEN. Bench B-9 and B-10 come after energizing approval.
