# R8 Building Bus — Requirements record + RS-485 Physical Layer Review (Wired Server Mode)

> **Rev B (2026-12-21) — reviewer ACCEPT WITH CHANGES on `2ddceb3`.** Changes are marked **[Rev B]**. Section 12 records the decisions. C6 safety corrections all stay.

**Status:** 2026-12-21, follows C6 `be2c53d`. Not a new architecture draft (reviewer decision 11): this file records the Building Bus requirements and Claude's physical-layer review for the schematic phase.
- All C6 safety decisions stay. **No LAN, no RJ45, no extra RS-485 transceiver, no extra UART.**
- **PCB fabrication: NO-GO. Energizing: NO-GO. No production tag. R7I unchanged.** Not a safety approval.
- Roles: **Codex** = Modbus register map + integration tests (`R8_CODEX_HANDOFF_MODBUS_BUILDING_BUS.md`). **Claude** = RS-485 physical layer (this file).
- Notation: [APPROVED] PO/reviewer · [PROPOSED] Claude · [VERIFY] datasheet/bench at schematic review or EVT · [ESTIMATE] not a quote.

## 1. Requirements recorded [APPROVED, PO 2026-12-21]
| # | Requirement |
|---|---|
| BB-1 | RS-485 #1 = CNX RoomBus V1 **Master**, inside the room only |
| BB-2 | RS-485 #2 (and #3 on SVC-200): firmware role **Field Bus Master** or **Building Bus Modbus RTU Slave/Server** — one role per port at a time; **never two masters on one bus** |
| BB-3 | Building Bus = Modbus RTU, Home Assistant direct (USB-to-RS485) or via per-floor industrial Modbus TCP/RTU gateway |
| BB-4 | Wi-Fi/MQTT optional (on/off); **Wired-only mode** supported |
| BB-5 | 20 rooms/bus recommended; **32 rooms/bus design target, only after EVT** |
| BB-6 | 9 600 / 19 200 / 38 400 / 115 200 baud; **default 38 400**; unique slave address |
| BB-7 | One segment per floor; RoomBus and local control keep working when the Building Bus or server fails |
| BB-8 | CAT5e/CAT6 solid copper; CAT6 F/UTP recommended; A/B on one twisted pair; signal common; daisy-chain, no passive star |
| BB-9 | **No 24 V across rooms** on the Building Bus. RoomBus inside the room is powered through the **eFuse** (C6 RB-04 → now approved) |
| BB-10 | Modbus commands go through the same Control Supervisor + hardware safety policy as MQTT; **no bypass of keep-alive or System Fault Latch** |

## 2. Port role consequences — **finding for the Product Owner**
| Product | RS-485 #1 | RS-485 #2 | RS-485 #3 |
|---|---|---|---|
| SVC-100 (Core) | RoomBus master | **Field A master _or_ Building Bus slave** | — |
| SVC-200 (Core + Expansion) | RoomBus master | Building Bus slave (recommended) | Field B master |

- **SVC-100 in Wired Server Mode has no field bus.** Port #2 cannot be a field master (meter, Modbus A/C, RS-485 mmWave, T/RH) and a Building Bus slave at the same time, and a third transceiver/UART is excluded by the brief.
- Consequence: in Wired-only mode an SVC-100 room has **no energy meter, A/C, T/RH or mmWave**. It still has: 4 outputs, keycard, 4 wall DI, 2 water pulse, RoomBus (wall switches).
- **[Rev B] Decided:** **W1** for SVC-100 Wired-only (basic room); **W2** supported (SVC-100 with Field Bus + Wi-Fi/MQTT); **Wired-only + Field Bus = SVC-200**. Original options kept below for traceability:
  - **W1** SVC-100 Wired mode = basic room (as above); rooms needing meter/A/C/sensors use SVC-200 (Building Bus on #2, field devices on #3). **Recommended for EVT**: no PCB change.
  - **W2** SVC-100 uses Wi-Fi/MQTT whenever field devices are needed (Wired-only not available for those rooms).
  - **W3** Field devices that HA can poll directly on the Building Bus (meter with its own address) — **not recommended**: puts third-party mains-side devices on the inter-room bus and breaks the room fault boundary.
- Default role at first power-up: **Field master** (no transmission until configured with devices). A port is switched to Building Bus slave only by commissioning (USB service or authenticated MQTT), stored in NVS; it never auto-detects.

## 3. THVD2410 suitability for the inter-room Building Bus
| Property | THVD2410 (TI SLLSF20B) | Need for Building Bus | Verdict |
|---|---|---|---|
| Bus fault | ±70 V DC on A/B, all modes | survive 24 V / PoE-48 V miswire | OK (transceiver side) |
| Common-mode range | ±25 V extended | ground-potential difference between rooms on one floor | OK with floating SELV PSUs + signal common (§5) |
| Unit load | 1/8 UL (up to 256 nodes) | 32 SVC + gateway + adapter | OK (≈ 4.3 UL) |
| Data rate | 500 kbps max | ≤ 115 200 bit/s | OK |
| ESD / EFT | ±12 kV IEC 61000-4-2 contact, ±4 kV IEC 61000-4-4 EFT | building wiring | OK |
| Surge (IEC 61000-4-5) | not integrated | inter-room runs | **external** SMAJ30CA kept + series element (§6) |
| Unpowered node | [VERIFY] bus pins high-impedance when VCC = 0 (no bus loading by a room that is off) | room power off must not block the floor | **VERIFY at schematic review**; EVT test "node power off" |
| Driver output into 50 Ω (100 Ω at both ends) | [VERIFY] V_OD min at R_L = 54 Ω, V_CC = 3.3 V | ≥ 1.5 V standard load | see §4 |
**Verdict:** THVD2410 is suitable for a **non-isolated, single-floor** Building Bus with the protections in §6. It is **not** an isolation device: floor-to-floor and building-to-building links need isolation at the gateway (§5).

## 4. Termination 100 Ω / 120 Ω and driver loading
- CAT5e/CAT6 differential impedance ≈ 100 Ω; legacy RS-485 cable ≈ 120 Ω.
- **Selectable termination per port [PROPOSED]:** SW-T1 = 120 Ω; SW-T2 = 600 Ω in parallel → 120 ∥ 600 = **100 Ω**. Settings: OFF / 120 / 100 Ω. Default OFF. Resistors 0805/1206, ≥ 0.25 W (24 V miswire across a terminator: 24²/100 = 5.8 W → the series protection element in §6 limits this; [VERIFY] fault case).
- **Loading:** both ends terminated with 100 Ω → 50 Ω differential load, vs 54 Ω (2 × 120 Ω ∥ 32 UL) in the TIA-485 driver test. Plus 32 × 1/8 UL (≈ 4 UL ≈ 3 kΩ) and one bias network.
  - Driver: V_OD into 50 Ω ≈ 0.93 × V_OD(54 Ω). At 3.3 V supply THVD2410 V_OD(54 Ω) min must be ≥ 1.5 V [VERIFY datasheet]; acceptance rule: **V_OD at the far end ≥ 0.5 V** measured in EVT at 200 m.
  - Cable: CAT6 23 AWG ≈ 0.066 Ω/m per conductor → 200 m ≈ 13 Ω each, 26 Ω loop. Far-end signal ≈ 50/(50+26) ≈ 0.66 × V_OD ≈ 1.0 V if V_OD = 1.5 V → **> 200 mV receiver threshold** with margin. CAT5e 24 AWG ≈ 0.084 Ω/m → 17 Ω each: ≈ 0.6 × V_OD.
- **Placement rule:** terminate only at the **two physical ends** of each floor segment (gateway/adapter end + last room). All other rooms OFF.

## 5. Bias, grounding, isolation, fault containment
### 5.1 Bias
- **One bias network per segment**, at the master end. Preferred: the gateway / USB adapter's own bias. SVC bias DIP **default OFF**; enabled only on the room designated in the installation plan if the master has no bias.
- With 50 Ω termination a full TIA-485 idle bias needs ≈ 390 Ω pull resistors (heavy). THVD2410 has receiver failsafe for idle/open/short bus [VERIFY thresholds]; so the SVC bias option stays the v3 value (≈ 560 Ω–1 kΩ) and is used only when required.
### 5.2 Grounding and signal common
- Signal common = one CAT6 pair (both wires in parallel) between all nodes; connected to each SVC **0 V** directly [PROPOSED; COM current measured in EVT T7].
- **Every room PSU must be SELV with a floating output**, or earthed at **one** point per floor only. Rooms with earthed 0 V on more than one point create ground loops through the signal common → EVT test (§8).
- **Shield (F/UTP foil + drain):** continuous along the floor; **earthed at one point only** (floor riser cabinet / gateway). At the SVC: drain to a dedicated SHLD terminal that passes through (IN↔OUT), **not** connected to 0 V [PROPOSED].
### 5.3 Isolation: non-isolated vs galvanically isolated
| | A. Non-isolated nodes + **isolated gateway per floor** [PROPOSED baseline] | B. Isolated RS-485 at every node | C. External isolation module per node |
|---|---|---|---|
| Hardware | THVD2410 as now | replace THVD2410 on #2/#3 by isolated transceiver + isolated DC/DC (or integrated, ADM2587E/ISO1410 class) | DIN isolator/repeater between SVC and bus |
| Brief compliance | yes | changes transceiver + layout barrier (not "added", but a PCB change) | yes, no PCB change |
| Cost per port | 0 | ≈ $4–7 [ESTIMATE] + area + creepage | ≈ $20–60 per module [ESTIMATE] + DIN width |
| CM tolerance | ±25 V (THVD2410) | kV-class | kV-class |
| Risk | ground loops/CM if PSUs are earthed in several rooms → install rules + EVT test | lowest | lowest, more wiring |
| Where it fits | one floor, one electrical distribution, floating SELV PSUs | different earth systems | special rooms only (another building, outdoor villa) |
- **[Rev B] Decided:** Option **A** approved **for controlled EVT only** (isolated gateway + floating SELV PSUs). This is **not** a certification of inter-room isolation. Sites where the ground topology cannot be guaranteed use **B or C at the connection points that need it**.
- (Original recommendation) **A** for EVT and standard hotel floors: isolation sits **at the floor gateway** (isolated RS-485 port) and on the HA USB adapter (isolated type). **C** for exceptions. **B** only if the EVT ground-potential test fails — decision for the reviewer.
- Answer to "per node or external?": **external isolation is acceptable** because each floor segment shares one electrical distribution and the SVC nodes are SELV with floating supplies; per-node isolation is not required for EVT. [Reviewer to approve the ground/isolation test plan, §8.]
### 5.4 Fault containment
| Fault | Effect | Containment |
|---|---|---|
| One room powered off | must not load the bus | THVD2410 unpowered high-impedance [VERIFY]; EVT test |
| Node DE stuck (transmitter on) | whole floor blocked | DE driven by UART RTS in RS-485 mode (hardware drops DE after the frame); DE pull-down at reset; supervisor watchdog. Residual: transceiver failure → floor down until the room is disconnected (pluggable terminal allows isolating one room) |
| A/B shorted together or to 0 V | floor bus down, no damage | ±70 V tolerant; gateway reports timeouts for all rooms; **rooms keep local control (BB-7)** |
| 24 V on A or B (miswire) | no conduction (SMAJ30CA standoff 30 V) | OK |
| Passive PoE 48 V on A/B | SMAJ30CA conducts → overheats | **series PTC per line (§6)** |
| Gateway / HA / server fails | no remote control | rooms continue: RoomBus, wall switches, keycard logic, Building-Bus-loss policy (hold/OFF per channel, same as RoomBus loss) |
| Duplicate slave address | two replies collide | commissioning tool + firmware duplicate detection (Codex); address set only by commissioning |

## 6. Protection, connector and labelling [PROPOSED — schematic items]
1. **Keep** per port: THVD2410 + SMAJ30CA on A and B to 0 V (ESD/EFT/surge).
2. **Add** for ports #2/#3: series **PTC (≈ 10 Ω class, resettable) on A and on B** [VERIFY MPN, e.g. 0805/1206 low-ohm PTC] so a sustained miswire (passive PoE, 24 V across a terminator) heats the PTC, not the TVS. The 10 Ω adds to the 26 Ω cable loop; checked in §4 margin [VERIFY at EVT].
3. **Split the field connector** on #2/#3 (C6 J_FA had 24V, 0V, A, B in one block):
   - **J_BUS2 / J_BUS3 = A, B, COM, SHLD** (4-pole, pluggable, keyed), label **"RS-485 A+ / B− / COM / SHLD — NOT ETHERNET / NO PoE"**;
   - **J_AUX2 / J_AUX3 = 24V_FIELD, 0V** (2-pole, different colour/pitch so it cannot be swapped), label "24 V field device supply — do not connect to Building Bus".
   - Firmware cannot switch the 24 V field supply; in Building Bus role the installer leaves J_AUX empty (installation rule; ± 1 terminal per port).
4. **No RJ45** anywhere on SVC. Building Bus cables are landed on screw/pluggable terminals (RJ45 only on the gateway side if the gateway has it).
5. Test points: A, B, COM per port; DE.
6. RoomBus J_RB stays as V1 (+24 V, 0 V, A, B) through the **RoomBus eFuse** [APPROVED].

## 7. Installation — hotel 5 floors × 20 rooms
```
                    ┌──────────────── Ethernet backbone (Modbus TCP) ─────────────────┐
 Home Assistant ────┤                                                                  │
 (server room)      │                                                                  │
                    ▼               ▼               ▼               ▼               ▼
              [GW F1, iso]    [GW F2, iso]    [GW F3, iso]    [GW F4, iso]    [GW F5, iso]   ← industrial Modbus TCP/RTU gateway,
               TERM ON          TERM ON …                                                       isolated RS-485, BIAS ON, shield earth here
                    │ CAT6 F/UTP: pair1 = A/B, pair2 = COM, foil+drain = SHLD
                    ▼
 Floor n:  GW ══ R01 ══ R02 ══ R03 ══ … ══ R19 ══ R20 (TERM ON, last room)
                 ║ addr 1  addr 2  addr 3        addr 19 addr 20
                 ║ (each R = SVC-200 or SVC-100; Building Bus on RS-485 #2; daisy-chain IN/OUT at the terminal; no star)
                 ║
                 ╚═ inside each room (not on the floor bus):
                      SVC RS-485 #1 RoomBus V1 master ── SW4 / TP / sensors  (24 V via eFuse, room only)
                      own 24 V SELV PSU, floating 0 V
```
- Per floor: 20 rooms, one segment, ≈ 200 m of cable including in/out loops [ESTIMATE: ≈ 10 m per room].
- Addresses 1–20 per floor (unique per segment; the gateway maps floor/unit-id for HA).
- Small sites (villas, ≤ 1–2 buses): HA host + **isolated USB-to-RS485 adapter** instead of a gateway.
- Polling estimate at 38 400 baud: one room poll (read ≈ 30 registers) ≈ 30 ms incl. turnaround → **20 rooms ≈ 0.6 s, 32 rooms ≈ 1.0 s** per cycle [ESTIMATE; measure in EVT]. 115 200 baud ≈ 3× faster.

## 8. EVT validation plan (Building Bus)
| Test | Setup | Pass criteria (proposed) |
|---|---|---|
| T1 node count | 10, 20, 32 nodes (5 real SVC + simulated nodes on the same transceiver type) | **[Rev B] 10 000 polls = preliminary screening only** (0 lost frames). Reliability target see T4 |
| T2 cable length [Rev B] | CAT6 F/UTP 50 / 100 / 200 m (305 m box), also CAT5e 200 m | far-end V_ID ≥ 0.5 V DC model check; **waveform captured in both directions** (gateway → last room and last room → gateway): rise time, overshoot/ringing, eye at the far receiver |
| T3 latency | HA → write coil → output readback | p50/p95/p99 recorded; target p95 ≤ 2 poll cycles |
| T4 errors / reliability [Rev B] | CRC errors, packet loss, timeouts per node | **Target frame-error rate ≤ 1e-5, demonstrated statistically:** with 0 failures, n ≥ 3/p = **300 000 frames** per configuration gives 95 % confidence (rule of three); with k failures use the one-sided binomial (Clopper–Pearson) upper bound ≤ 1e-5 at 95 %. At ≈ 30 ms per transaction, 300 000 frames ≈ 2.5 h per configuration (cable length × node count × baud). Failures are classified (CRC / timeout / no reply) |
| T5 failure [Rev B] | node power off; cable disconnect mid-segment; gateway off; **A/B short; transmitter stuck ON**; duplicate address | node off / disconnect / gateway off: the rest of the floor keeps communicating (except the cut part). **A/B short or a stuck transmitter: the whole floor Building Bus may stop — allowed.** In **every** case RoomBus and local control in every room keep working (wall switches, keycard, outputs per local policy) |
| T6 local control | Building Bus down | wall switches, keycard, RoomBus work; outputs follow local policy |
| T7a CM immunity [Rev B] | a **galvanically isolated, current-limited** test source applies common-mode voltage between an **isolated** node group and the rest, per the reviewer-approved plan. **Never inject a voltage directly between COM conductors that are connected together** | communication error-free up to the approved CM level; no damage |
| T7b ground-loop current [Rev B] | PSUs earthed at 1 point vs 2 points; measure COM / shield current with a clamp meter | current recorded; limit set by the reviewer |
| T7c COM discontinuity [Rev B] | COM wire opened at one room / mid-segment | behaviour recorded (errors allowed); no damage; recovers when COM is restored |
| T7d unpowered node [Rev B] | 1, 5, 10 rooms unpowered on a live segment | no bus loading beyond the datasheet leakage; no back-powering of the node through A/B; others communicate |
| T8 miswire [Rev B] | 24 V on A/B; passive PoE 48 V on A/B (current-limited source); 24 V across a terminator | no damage; the selected protection element (§13) trips; TVS within its rating; recovers |
| T9 Wired-only HA | SVC Wi-Fi OFF; HA via USB-RS485 and via gateway | full control + status via Modbus only |
| T10 safety parity | Modbus commands vs C6 safety cases (SFL locked, KA dropped, readback mismatch) | Modbus cannot switch an output that MQTT could not; SFL release refused over Modbus |

## 9. BOM delta and prototype estimate
| Item | Core (SVC-100) | Expansion |
|---|---|---|
| Series PTC ×2 per Building-Bus-capable port | +$0.15 (#2) | +$0.15 (#3) |
| 100/120 Ω termination (extra 600 Ω + DIP position) | +$0.03 | +$0.03 |
| Connector split (4-pole bus + 2-pole aux instead of 4-pole) | +$0.25 | +$0.25 |
| RoomBus eFuse (C6 RB-04, now approved) | +$1.2 [ESTIMATE, MPN at schematic] | — |
| **New estimate @100** | **≈ $22.4** (C6 $20.8) | **≈ $11.2** |
- Above the $18–20 target because of the approved RoomBus eFuse and protection; no safety item removed.
- **EVT 5 units [ESTIMATE, JLC-style]:** Core ≈ $200–250, Expansion ≈ $100–120 (from v4 §14.3, + parts above).
- **Building Bus test kit (off-board) [ESTIMATE]:** isolated USB-to-RS485 adapter ×1–2, one industrial Modbus TCP/RTU gateway with isolated port, CAT6 F/UTP 305 m box ×1 (+ CAT5e 305 m), 24 V PSUs for 5 rooms. Prices to be quoted.

## 10. Open items
| # | Item | Owner |
|---|---|---|
| BB-O1 | **SVC-100 port conflict (§2): choose W1/W2** | Product Owner |
| BB-O2 | Isolation strategy A (gateway-isolated) vs B/C; approve ground test plan T7 | Reviewer |
| BB-O3 | Modbus fault-reset policy: proposed **no SFL release over Modbus** (unauthenticated bus) | Reviewer |
| BB-O4 | [VERIFY] THVD2410 V_OD at 54 Ω / 3.3 V, unpowered bus leakage, failsafe thresholds; PTC MPN; eFuse MPN | Claude (schematic review) |
| BB-O5 | Gateway / USB adapter models for EVT | Product Owner / Claude |

## 11. Deliverables status
| Deliverable (PO list) | Status |
|---|---|
| RS-485 physical layer review | **this file** |
| Building Bus installation diagram (5 × 20) | §7 |
| Modbus firmware handoff | `R8_CODEX_HANDOFF_MODBUS_BUILDING_BUS.md` |
| Prototype 5-unit estimate | §9 |
| Updated BOM | §9 deltas; full BOM is produced from the schematic |
| KiCad schematic + ERC report | **not started** — next step under the conditional schematic gate (C6 §10), after BB-O1 |

## 12. Rev B — reviewer decisions on `2ddceb3`
| # | Decision | Where |
|---|---|---|
| 1 | W1 for SVC-100 Wired-only; W2 supported; Wired-only + Field Bus = SVC-200 | §2 |
| 2–3 | Option A for controlled EVT only (not an isolation certification); B/C where ground topology cannot be guaranteed | §5.3 |
| 4 | T7 split into T7a–T7d; no direct injection between connected COMs; isolated, current-limited test set | §8 |
| 5 | **Forbidden over Modbus: SFL release, Factory Reset, Safety Configuration, broadcast actions, reserved function codes** | Modbus handoff rev B |
| 6 | J_BUS = A/B/COM/SHLD and J_AUX = 24V_FIELD/0V approved; **connectors that cannot be swapped** | §14 |
| 7 | PTC is a candidate only; 10 Ω not frozen; compare PTC / low-R protection / TBU incl. coordination | §13 |
| 8 | Termination/load recalculated: CAT6 100 Ω, cable R, series element, all nodes; waveform both directions | §15, T2 |
| 9 | T5 corrected | §8 |
| 10 | Modbus integration tests: unauthorized writes, broadcast, duplicate address, flooding, Modbus Serial Line timing | handoff rev B |
| 11 | 10 000 polls = screening; 1e-5 with a statistical sample | §8 T1/T4 |
| 12 | 20 rooms/bus recommended, 32 design target, 38 400 baud, EVT required | §1 |
| 13 | Start KiCad schematic now; close [VERIFY] items in schematic review | schematic |

## 13. Series protection element on A/B — comparison [Rev B, PROPOSED, not frozen]
Element sits in each node's **tap** (between the terminal and the transceiver/TVS/terminator), so it is not in the trunk. The terminator is placed **behind** the element (§15) so a miswire across A/B cannot burn it.
| | PTC (low-R polymer, SMD) | Low-R fusible / pulse resistor | TBU (Bourns TBU-CA class, bidirectional current limiter) |
|---|---|---|---|
| Series R (each line) | ≈ 1–10 Ω (part-dependent) [VERIFY] | 2.2–10 Ω | ≈ 5–10 Ω [VERIFY] |
| Reaction to sustained miswire (24 V, passive PoE 48–57 V) | trips in 0.1–10 s (I²t), resets | must not open for 24/48 V into TVS unless chosen to fuse → permanent damage | trips in ≈ µs at trigger current, blocks up to its V_imp rating, resets when fault removed |
| Coordination with SMAJ30CA (V_BR ≈ 33 V) | TVS carries fault current until PTC trips → check TVS average power for the trip time [VERIFY] | TVS current limited only by R: 48 V − 33 V / 10 Ω ≈ 1.5 A continuous → TVS overheats → **not acceptable alone** | TBU limits current within µs → TVS stress minimal ✓ |
| Coordination with surge (IEC 61000-4-5) | adds R → helps TVS | adds R → helps | needs a primary clamp on the line side if V > TBU rating (GDT/MOV) for high surge levels [VERIFY level] |
| Effect on signal (§15) | small | small | small |
| Cost per port (2 lines) [ESTIMATE] | ≈ $0.10–0.20 | ≈ $0.05 | ≈ $1.0–2.0 |
- **Proposal for schematic:** footprint compatible with PTC (1206) **and** fusible resistor; TBU evaluated on 2 EVT units if PTC trip time vs TVS dissipation fails the calculation [VERIFY at schematic review with the chosen MPNs]. Target series R ≤ 5 Ω per line (reflection, §15).

## 14. Connectors that cannot be swapped [Rev B, APPROVED concept]
- **J_BUS** (A, B, COM, SHLD): 4-pole pluggable, **3.81 mm pitch**, keyed.
- **J_AUX** (24V_FIELD, 0V): 2-pole pluggable, **5.08 mm pitch**, different colour.
- Different pitch → a J_BUS plug cannot enter J_AUX and vice versa. Labels as §6. MPNs at schematic [VERIFY stock].

## 15. Termination and load — recalculated [Rev B]
Model (`docs/svc100_din_r8/calc/rs485_load.py`, DC): driver Thevenin V_OD = 1.5 V into 54 Ω with R_out = 20 Ω [ASSUMPTION — VERIFY THVD2410 V_OD/I_OS data]; 32 rooms + gateway equally spaced; each room tap = 1/8 UL (96 kΩ) + 2 × R_s; terminator 100 Ω at the gateway (no series element) and at the last room **behind** its R_s; cable loop resistance 2 × R/m × spacing; transmitter at the gateway **or** at the last room.

| Cable | Length | R_s per line | Driver load | V_ID at far receiver (TX at gateway / TX at last room) |
|---|---|---|---|---|
| CAT6 23 AWG (0.066 Ω/m) | 200 m | 0 Ω | 55 Ω | 1.19 / 1.19 V |
| CAT6 | 200 m | 5 Ω | 57 Ω | 1.11 / 1.11 V |
| CAT6 | 200 m | 10 Ω | 59 Ω | 1.04 / 1.04 V |
| CAT5e 24 AWG (0.084 Ω/m) | 200 m | 10 Ω | 60 Ω | 1.00 / 0.99 V |
- All cases > 200 mV receiver threshold with ≈ 5× margin at DC; driver load stays close to the 54 Ω test load.
- **AC (reflection):** the end-room terminator seen from the trunk = 100 + 2 R_s → Γ = 2R_s / (200 + 2R_s): **R_s 5 Ω → 4.8 %, 10 Ω → 9.1 %**. Hence target R_s ≤ 5 Ω; waveform in both directions is mandatory in EVT (T2).
- Bias (gateway only) adds no differential DC load in this symmetric model; its idle voltage across 50 Ω must be checked for the chosen gateway [VERIFY].
- Full table: `docs/svc100_din_r8/calc/rs485_load_table.txt`.
