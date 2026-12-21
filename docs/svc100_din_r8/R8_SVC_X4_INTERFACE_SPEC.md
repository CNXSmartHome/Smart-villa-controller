# SVC-X4 — External 4-Channel Output Expansion: Interface Specification and Feasibility (A4)

| | |
|---|---|
| Request | Future Expansion Architecture — SVC-X4 (2026-12-21) |
| Scope of A4 | Interface specification + feasibility **only**. No SVC-X4 schematic or PCB until separately approved. |
| Base | R8 Core (A3 `a77da32`, ECO-1…ECO-9 proposed), PO decision 2026-12-21: SVC-100 and SVC-200 both in **DIN 6M**; SVC-200 = 6 outputs |
| Owners | Claude: hardware interface, safety architecture, bus physical layer, budgets. Codex: protocol codec, message definitions, firmware (requirements in `R8_CODEX_HANDOFF_BUS_MANAGER.md` §12). |
| Evidence | `calc/x4_bus_budget.py` → `calc/x4_bus_budget_out.txt`; RoomBus V1 data from `R8_ROOMBUS_V1_RECONCILIATION.md` (P1, P8, L2, L5, RB-04) |
| Gates | unchanged — no fabrication, no energizing, no 230 VAC, no production tag |

**Result in one line:** SVC-X4 can be supported with **no change to the Core hardware or to its 6M size**, by running X4 on an existing RS-485 port with the RoomBus V1 frame format and a new device class, and by giving every X4 its own local safety block (hardware keep-alive, UV/OV, SFL with edge-triggered explicit re-arm, power-on OFF). Output state is never restored automatically.

---

## 1. Bus selection (requirement 1)

Raw I²C outside the housing is excluded. Options with the existing transceivers (no new transceiver on the Core):

| Option | Port | Pros | Cons | Verdict |
|---|---|---|---|---|
| **R — RoomBus #1** | present on SVC-100 and SVC-200; Core is always master | no extra port; existing V1 codec, polling scheduler and addressing (1–247); same cable as room devices | shared bandwidth: with 16 room nodes the cycle goes from 77.8 ms to 88.7 ms (2 × X4) and 99.7 ms (4 × X4) — the 4 × X4 case reaches the RoomBus p95 < 100 ms target (L5); a RoomBus short (eFuse trip) also stops X4 (fail-safe) | **Allowed, limited**: ≤ 2 X4 with 16 room nodes, ≤ 4 X4 with ≤ 8 room nodes |
| **F — Field bus as "X-Bus master" role** | #2 Field A (Core, both products); #3 Field B (SVC-200) | dedicated bandwidth: 4 × X4 cycle ≈ 22 ms, 8 × X4 ≈ 44 ms; fault domain separate from room devices | on SVC-100 port #2 is also the Building Bus (Wired Server Mode) port — only one role at a time | **Preferred** when the port is free |
| N — new port | — | — | needs a transceiver/UART → changes the Core (not allowed) | rejected |
| I — I²C/ribbon | — | — | not allowed outside the housing | rejected |

**Recommendation — "CNX X-Bus":** one application protocol (RoomBus V1 framing, CRC, addressing, master polling, one outstanding transaction) with a new **X4 device class**, usable on:
- **SVC-200:** port #3 Field B in role "X-Bus master" (default); RoomBus as fallback.
- **SVC-100:** port #2 Field A in role "X-Bus master" if Building Bus is not used; otherwise RoomBus within the limits above.
Port role is a configuration item; one port cannot be Building Bus slave and X-Bus master at the same time. X4 must never share a segment with Modbus devices.

## 2. Physical layer (requirements 8, 9)
| Item | Specification |
|---|---|
| Electrical | RS-485 half duplex, 115 200 8N1 (fallback 38 400 per segment), THVD2410 class transceiver on X4 (±70 V bus fault tolerance, fail-safe receiver), 1/8 unit load or better |
| Topology | daisy chain, termination 120 Ω only at both physical ends, bias only at the master (P3); stubs ≤ 0.3 m [installation guide] |
| Connector on X4 | 2 × 4-position 3.81 mm pluggable (IN / OUT): **A, B, 0V, SHIELD/FE** — **no 24 V on the X4 bus connector** |
| Power | every X4 has its **own 24 V SELV input** (4-position, 5.08 mm, loop-through) from the same PSU group as the Core; X4 must not draw from the RoomBus 24 V pair (eFuse 1.14–1.26 A, room nodes already ≈ 0.74 A, RB-04) |
| Common reference | 0 V of X4 and Core must be the same PSU 0 V (RS-485 recommended common-mode range −25…+25 V for THVD2410; ±70 V abs max). Separate PSUs only with a 0 V bond wire in the bus cable |
| Protection on X4 bus port | same as Core ECO-9 proposal: bidirectional TVS with V_WM ≥ 58 V, series PTC in A/B before termination/bias, Schottky in any bias pull-up, 1 W terminator; sustained 48 V and 24 V miswire must not damage X4 or back-feed its 3V3 |
| Protection on X4 power input | fuse, reverse-polarity, input TVS, bulk, and local UV/OV as in §5 |

## 3. Addressing and output numbering (requirement 2)
- Address: 4-position DIP on X4 → **address 1…15** inside the X4 class (bus address = X4_BASE + n, X4_BASE from the RoomBus address plan, e.g. 200 → 201…215, within 1–247, L2). Address 0 = factory default "unconfigured" → the module never arms.
- Identity: every X4 reports UID, hardware rev, firmware rev, address DIP value.
- **Provisioning is explicit:** the Core binds {port, address, UID}. An unknown or duplicate UID/address is reported and never armed (same rule as the villa platform: no auto-provisioning).
- Output numbering is continuous and stable: `global = core_outputs + 4 × (n − 1) + k` (k = 1…4). SVC-100: OUT1–4 on Core, X4 #1 = OUT5–8, #2 = OUT9–12 … SVC-200: OUT1–6 on the controller, X4 #1 = OUT7–10 … Numbering is by **address n**, not by discovery order, so replacing a module keeps the numbers.
- Maximum: 15 X4 per X-Bus port by address space; practical limit from bandwidth and T_COMM (§7): **8 per dedicated port**, 2–4 on RoomBus.

## 4. Protocol requirements (application layer; codec by Codex)
| Message | Direction | Purpose / rule |
|---|---|---|
| X4_INFO | X4 → Core (on poll) | UID, revs, address, local state (LOCKED / ARMED / TRIPPED + reason), UV/OV/FAULT flags, output readback |
| SESSION_OPEN | Core → X4 | Core boot_id + random session nonce. Any change of boot_id or nonce ends the previous session **and disarms** X4 |
| ARM_REQUEST → ARM_CONFIRM | Core → X4, two steps ≥ 50 ms apart | explicit re-arm; accepted only in state LOCKED with no active trip cause, local UV clear, outputs OFF, readback OFF |
| OUTPUT_SET | Core → X4 | **absolute** state for all 4 channels + per-channel timer mode + sequence number + TTL; the frame itself is the keep-alive |
| STATUS | X4 → Core (reply) | applied state, readback, fault/trip flags, sequence echoed |
| TRIP_CLEAR | Core → X4 | clears a latched trip record only; does **not** arm |
Rules: one outstanding transaction; no unsolicited X4 transmission; no broadcast (L2); CRC failure / wrong session / old sequence → frame ignored and **not** counted as keep-alive; commands never queued for later replay.

## 5. X4 local safety architecture (requirements 4, 5, 7)
Each X4 carries its own copy of the Core safety concept (the A3/ECO versions), so it is safe **without** the Core:

| Function | X4 implementation (hardware unless stated) |
|---|---|
| Power-on default OFF | SFL powers up TRIPPED (latch CLR from local PG_3V3 and PG_24V_X); all INx pull-downs; rail-switch gate pull-up; command register cleared at reset (MCU) |
| Local hardware watchdog | two 74LVC1G123-class monostables (t_W ≈ 17–24 ms) retriggered by the X4 MCU **only** after a valid OUTPUT_SET for the current session within T_COMM (firmware rule). MCU hang, reset or lost Core → no edges → outputs OFF in ≤ t_W after the MCU stops |
| Two independent cut paths | INx = command AND KA_EN1 (fast); rail switch from KA_EN2 (removes VS from the driver) |
| UV protection | TPS3808-class supervisor on the X4 24 V input → PG_24V_X in the SFL CLR and D inputs (ECO-1 style) |
| OV protection | 3V3 over-voltage inhibit pulling the rail-switch drive low (ECO-5 style) |
| Explicit re-arm | SFL released only by a **rising edge** of the MCU's release line (Schmitt) with D = FAULT_N · PG_3V3 · PG_24V_X; a held-high release line cannot re-arm (ECO-1 style). Firmware produces the edge only after ARM_REQUEST + ARM_CONFIRM of the current session |
| Output driver | TPS4H160B (THER = HIGH latch), 4.7 kΩ series per A3, freewheel per channel, readback per channel |

**State machine (X4 firmware + hardware):**
`LOCKED` (power-on / after any trip) → [session open + ARM_REQUEST + ARM_CONFIRM, all checks OK, release edge] → `ARMED` (outputs OFF until an OUTPUT_SET) → `ACTIVE` → any of {T_COMM expired, boot_id/nonce change, CRC/session errors > N, local UV/OV, driver FAULT, KA expiry, MCU reset} → `TRIPPED` (outputs OFF by hardware, **command register cleared**, timers cancelled) → `LOCKED`.
**No automatic restore:** after comm loss, Core reset, X4 reset or X4 power return, the previous output state is never re-applied by X4 or by the Core firmware; outputs return only through ARM and fresh OUTPUT_SET frames (and Sequential Start, §6).

**Priority (requirement 7):** hardware trip (UV, OV, FAULT, KA expiry, SFL) **>** safety firmware (disarm on comm loss / session change) **>** interlock **>** timers **>** user / automation commands. Timers act only through the command register, which is ANDed with KA_EN in hardware; a timer can never release the SFL, retrigger the keep-alive, or keep an output on after a trip.

## 6. Firmware functions to prepare (requirement 6, Codex)
Executed on the node that owns the output (Core for its own outputs, X4 for X4 outputs) with identical semantics; parameters configured by the Core and stored in X4 non-volatile config (state is never stored).
| Function | Definition | Safety rule |
|---|---|---|
| On delay | output turns ON t_on after the ON command | cancelled by any trip/disarm |
| Off delay | output stays ON t_off after the OFF command | trip/disarm overrides immediately (no delayed OFF) |
| Pulse | ON for t_pulse then OFF (one-shot) | max t_pulse configurable; cancelled by trip |
| Sequential start | after ARM or a multi-channel ON, channels switch ON one by one with ≥ t_seq (default 150 ms, ≥ FW-SFL-3) | limits inrush on the 24 V supply; applies to Core + all X4 together |
| Auto-off | ON output turns OFF after t_max | independent of comm; a trip turns OFF earlier |
| Interlock | groups of channels where at most one may be ON (e.g. motor up/down) with dead-time t_dead | software interlock mandatory; hardware pair interlock is an X4 hardware option to evaluate at X4 design (cross-gating 1↔2, 3↔4) |

## 7. Timing: T_COMM and shutdown time
- T_COMM (X4 comm-loss timeout) = 3 × the X4 polling interval, minimum 100 ms. Dedicated X-Bus: 4 × X4 → cycle ≈ 22 ms → T_COMM 100 ms; 8 × X4 → ≈ 44 ms → T_COMM ≈ 130 ms. RoomBus with 16 room nodes: 2 × X4 → ≈ 89 ms cycle → T_COMM ≈ 270 ms (`x4_bus_budget_out.txt`).
- Worst-case outputs-OFF time after the Core stops talking = T_COMM + t_W (≤ 24 ms) + driver turn-off → **≤ 0.3 s on RoomBus, ≤ 0.16 s on a dedicated port.** Acceptable for contactor loads; the reviewer should confirm.
- After the X4 MCU itself hangs: ≤ t_W (24 ms), independent of the bus.

## 8. Power budget (requirement 8)
| Item | Value [ESTIMATE] |
|---|---|
| X4 logic (MCU without radio, transceiver, logic) | ≈ 50 mA at 3.3 V → ≈ 0.2 W, ≈ 9 mA at 24 V |
| X4 outputs | 4 × hold current (0.1 A → 0.41 A total; 0.5 A → 2.0 A); inrush ≈ 1 A/ch, staggered by Sequential Start |
| PSU sizing rule | PSU ≥ Σ(Core + all X4 hold currents + RoomBus 0.74 A) × 1.25 + largest simultaneous inrush; per-X4 input fuse sized like the Expansion (3.5 A class) after the CHINT coil data |
| RoomBus 24 V pair | not used by X4 |

## 9. Connector and DIN size feasibility of SVC-X4
- Terminals: 24 V in 4P (5.08) + bus IN/OUT 4P + 4P (3.81) + outputs 6P (3.81: OUT1–4, 0V, 0V) = 18 positions → fits one 4M housing (32 at 3.5 / ≈ 29–32 at 3.81) with spare.
- Board content ≈ Expansion board (A2: ≈ 5 370 mm² routable single-side incl. terminals) + MCU + local UV/SFL/OV logic ≈ **6 000–6 500 mm²** → **4M TIGHT** (single PCB both sides) / **6M comfortable**. With 4 × 1M contactors: X4 system = 8M (4M module) or 10M (6M module). Decision at X4 design approval.

## 10. Impact on the A4 Core (requirement 9)
- **No Core hardware change** is required: X4 uses existing RS-485 ports, existing transceivers and existing protection; the Core stays 6M with all A3/ECO safety content unchanged.
- Core firmware: port role "X-Bus master", X4 device class, provisioning table, output numbering, session/arm handshake, timer engine — Codex (§12 of the handoff).
- The Core's own outputs keep their hardware safety independent of X4; an X4 failure never affects Core outputs, and a Core output trip does not need to trip X4 (configurable "system trip" propagation by firmware, default: Core SFL trip → Core sends no keep-alive to X4 → X4 off by T_COMM).

## 11. FMEA summary (bus level)
| Failure | Effect | Safe state |
|---|---|---|
| Bus cable cut / connector off | X4 gets no frames | T_COMM → TRIPPED → OFF, LOCKED |
| Core reset / power loss | no frames, then a new boot_id | OFF by T_COMM; new session required; no restore |
| X4 MCU hang | no KA edges | OFF ≤ t_W |
| X4 24 V dip | UV | SFL trip, OFF, LOCKED; ARM required after recovery |
| Bus short A–B / A–0V | no communication | OFF by T_COMM (all X4 on that port) |
| 48 V / 24 V miswire on bus | protection per §2 | no damage, no 3V3 back-feed (to be bench-tested) |
| Duplicate address / unknown UID | Core refuses to provision | module stays LOCKED |
| Stuck transmitter on one X4 | bus blocked | other X4 time out → OFF; fault visible on Core |
| Corrupted / replayed frame | CRC / sequence / session check | ignored, not counted as keep-alive |

## 12. Open items / approvals
1. Approve "CNX X-Bus" = RoomBus V1 framing + X4 device class, port-role rules (§1) and limits (≤ 2 X4 on RoomBus with 16 room nodes).
2. Confirm worst-case comm-loss OFF time (≤ 0.3 s RoomBus / ≤ 0.16 s dedicated).
3. X4 address range in the RoomBus address plan (X4_BASE).
4. Hardware pair-interlock option on X4 (cost/area) — decide at X4 design.
5. X4 DIN size (4M tight / 6M) and housing.
6. Bench validation of bus miswire protection (shared with Core ECO-9).
