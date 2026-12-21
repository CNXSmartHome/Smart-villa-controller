# R8-SCH-C6-A5 candidate — Priority-0 items, corrected FMEA and ECO-6 equivalence

Basis: Independent A4 Review Decision (HEAD `a138d0e`).
Schematic: A5 candidate `svc_pwr.kicad_sch` / `svc_cpu.kicad_sch` (commit `7de4fbb`), native ERC 0/0, parity 0, B2B 68/68.

Rows below replace the A4 rows of the same ID. A4 rows that are not repeated here still apply.

**Corrections to A4:**
- The A4 FMEA stated the safe state as "outputs OFF and RoomBus power OFF". The schematic did not do that. The statement is withdrawn; see D-03.
- The A4 ECO-6 table said ground loss was covered by CPU_PRESENT, but FMEA B2B-05 said CPU_PRESENT stays HIGH on ground loss. The two contradicted each other. Both are replaced by D-02 below.

## D-01 — KA_ARM / KA_KILL_N short (A4 argument REJECTED by reviewer — accepted)

The reviewer is right. SN74LVC1G123 triggers on a CLR rising edge when A = L and B = H.

With KA_KILL_N = KA_ARM, every ARM high phase sets KA_EN, whatever the order of the edges (`calc/ka_trigger_a5_out.txt`, RESULT 4). **The short is unsafe.**

A5 changes:
1. **Physical separation.** KA_ARM (pin 7) and KA_KILL_N (pin 11) sit in the guarded block. Every adjacent and diagonal neighbour is GND (`calc/b2b_a5_check_out.md`: 0 rule failures, 0 diagonal residuals). A connector-level short between them is no longer possible without also bridging GND. A bridge to GND gives ARM stuck LOW (no keep-alive) or KILL_N LOW (killed): both safe.
2. **AC-coupled trigger** (10 nF / 10 k, 1 k series into B). B is HIGH only for ≤ 157 µs after an ARM rising edge.
   - A CLR rising edge outside that window cannot trigger.
   - A stuck-HIGH ARM gives at most one pulse (≤ 1 tW) instead of one per CLR edge.
   - This does **not** make the ARM/KILL short safe. It removes the A4 case "ARM held HIGH plus any CLR edge = pulse".
3. **Layout rule LR-3.** KA_ARM, KA_KILL_N, FLT_REL and OUTx_CMD are routed with GND guard and no parallel adjacent run on PCB A or PCB B.
   - Residual: a short inside the ESP32 module or between IC pads.
   - Covered by proof test PT-07 (DFT plan) only as detection, not prevention. **Residual remains for review.**

## D-02 — Ground loss between PCB A and PCB B (OPEN → redesigned)

In A5 the presence pins are GND-referenced:
- CPU_PRES1_N (pin 1) and CPU_PRES2_N (pin 67) are tied directly to PCB B GND and pulled up to +3V3 on PCB A.
- CPU_PRESENT = NOR(PRES1_N, PRES2_N), using 74LVC1G02.

| Case | Result |
|---|---|
| PCB B absent / header out | Both HIGH → CPU_PRESENT = 0 → PWR_OK = 0 → CLR, KA_CLR → OFF |
| All 33 GND pins open, PRES pins intact | The PRES pins are themselves copper from PCB B GND to the PCB A logic input. PCB B ground is then still present through 2 pins, so ground is not lost. |
| All GND pins **and** both PRES pins open | Both PRES pulled HIGH → CPU_PRESENT = 0 → safe |
| One PRES pin open | That PRES = HIGH → CPU_PRESENT = 0 → safe (loss of function) |
| PRES shorted to an adjacent pin | All adjacent and diagonal neighbours are NC → no short partner. A short to +3V3 elsewhere → HIGH → safe |
| PRES shorted to GND on PCB A side (trace fault) | Reads "present" while PCB B may be absent. This is a latent single fault: the other PRES pin still detects absence. Two faults are needed. PT-03 tests each pin separately. |
| Partial mating (one end) | The lifted end's PRES reads HIGH → safe |

Remaining gap, stated honestly: CPU_PRESENT proves that PCB B ground is connected through at least the two PRES contacts. It does not prove that every GND contact is intact.
- With fewer good GND contacts, signal ground bounce rises. That is a signal-integrity and EMC topic, not loss of the safe state.
- An independent ground-integrity monitor beyond this (for example a 4-wire contact resistance check) is **not proposed**. Reviewer decision requested.

## D-03 — Safe-state definition for RoomBus power (OPEN → proposed requirement REQ-RB-1, PO/reviewer approval needed)

**Proposed REQ-RB-1** (A5 schematic follows it; it is not approved yet):

| Event | Coil outputs | RoomBus 24 V power (J_RB) | Reason |
|---|---|---|---|
| 24 V undervoltage (≤ 17.10–18.92 V falling) | OFF (PG_24V → PWR_OK) | **OFF** (eFuse UVLO comparator, ECO-4C) | Bounded datasheet thresholds; no dependency on 3V3 or firmware |
| RoomBus overcurrent / short | unaffected | OFF / auto-retry (eFuse) | Unchanged |
| SFL trip (driver fault, rail fault) | OFF, latched | **stays ON** | RoomBus feeds SELV keypads and sensors, not actuators. RoomBus devices with outputs (X4) have their own T_COMM safe state (X4 spec §4). |
| CPU loss (CPU_PRESENT = 0, KA timeout, firmware hang) | OFF | **stays ON** | Same reason. Nodes reach their safe state by T_COMM expiry. |
| 3V3 loss | OFF | stays ON while 24 V is OK | eFuse is independent of 3V3 |

If the PO or reviewer requires RoomBus OFF on SFL trip or CPU loss, A6 adds an open-drain pull-down on SHDN driven by NOT(SFL_OK·CPU_PRESENT). The SHDN test point is kept for that reason. That design would re-introduce the SHDN current-bound question.

The A4 rows E4-01 to E4-06 are replaced by the ECO-4C rows in `R8_SCH_A5_REVISED_ECO_PROPOSALS.md` §ECO-4C.

## D-04 — Cross-channel command short, B2B-08 (reclassified: UNSAFE single fault without mitigation)

**Mechanism.** OUTx_CMD shorted to OUTy_CMD while firmware drives x = HIGH and y = LOW. The two ESP32 outputs fight. The node settles between VIL and VIH, so the 74LVC08 input is undefined and channel y may switch ON.

**A5 mitigation:**
- At the B2B, every CMD pin has GND on all adjacent and diagonal positions, so a connector short between CMDs is not possible.
- On PCB A and PCB B, layout rule LR-3 applies.

**Residual.** Pad-to-pad or in-module shorts. These are detected only after the fact by OUTx_RB mismatch, which disarms (FW-A4-8 / FW-A5-4). **Not prevented: reviewer decision.**

**Hardware alternative offered (not drawn):** complementary command pairs (OUTx_CMD and OUTx_CMD_N, with AND(CMD, NOT CMD_N) on PCB A). This uses 6 more GPIOs and 6 more guarded B2B pins. It turns a CMD-to-CMD short into a detected invalid code.

## D-05 — Local rail loss and recovery (OPEN → redesigned)

A5 adds two TPS3808G01 supervisors, one per output rail (rail B on SVC-200 only):
- Trip point 17.39–18.26 V.
- Outputs RAIL_OK_A and RAIL_OK_B are read individually on TCA #2 P12/P13 and combined as RAIL_OK.
- TRIP_OK = (OUT_FAULT_N · RAIL_OK) + KA_DLY_N.
- A local rail dip ≥ 20 µs below the trip point clears the SFL. Rail recovery does **not** restore outputs; a fresh FLT_REL edge and the FW-A4-1 sequence are required.
- Blanking now starts from KA_EN1·KA_EN2. It has a fast-discharge diode, so a normal KA expiry cannot race the rail decay.

Open items (`calc/rail_monitor_a5_out.txt`):
- R-D05-1: contactor drop-out voltage must be < 17.39 V (CHINT data pending).
- R-D05-2: blanking minimum must exceed ramp + tD 1.75 ms. The current margin is 0.85 ms, provisional.
- R-D05-3: dips inside the blanking window are masked → FW-A5-3.
- OPEN-R1: supervisor hysteresis not specified.

## ECO-6 equivalence table (corrected)

| Fault | A3 two-board (Core + Expansion) | A5 common | Equivalent? |
|---|---|---|---|
| Rail B loss (rail switch B open / fails) | Expansion UV latched the Expansion | Rail B supervisor → TRIP → SFL clear → **all** outputs OFF, re-arm needed | yes (stricter) |
| Rail B transient loss then recovery | Expansion UV latch, re-arm | Same as above if ≥ 20 µs and below trip; R-D05-1/3 residuals | yes, with stated residuals |
| Rail A loss / recovery | Core: not detected locally (A3 gap) | Detected (rail A supervisor) | improved |
| Ground loss PCB A↔B | n/a (single board) / J_EXP ground loss → Expansion UV | D-02 table | yes, with stated gap |
| Ground loss of the whole device (24 V return) | All logic unpowered → OFF | Same | yes |
| Connector fault | J_EXP 2×9 partial mating | B2B 2×34 guarded, CPU_PRESENT at both ends | yes |
| Stale command after local recovery | Expander outputs could hold commands | No expander outputs; SFL clear + FW-A4-1 | improved |

## Updated latent-fault list (input to DFT plan)

| ID | Fault | Proof test |
|---|---|---|
| S-01 | SFL ~PRE open | PT-01 |
| S-04 | CLR_N stuck HIGH | PT-02 |
| S-05 | PWR_OK stuck HIGH | PT-03 |
| S-08/09 | Blanking RC fault | PT-04 |
| B2B-05 / D-02 | Single PRES pin shorted to GND on PCB A | PT-03 |
| D-01 | ARM/KILL short outside the connector | PT-07 |
| D-05 | Rail supervisor stuck OK | PT-05 |
| V-07 | Rail B supervisor not fitted on SVC-200 | PT-06 / production test |
