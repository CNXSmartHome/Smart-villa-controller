# SVC-100 DIN R8 — Architecture Decisions (draft for independent review)

**Status:** DRAFT, 2026-12-21. Architecture only: no schematic, layout or BOM has been made yet.
**Branch:** `hardware/svc100-din-r8-claude` (from R7I `09ad7fa`). R7I stays frozen and unchanged.
**Review:** this document goes to the independent reviewer (ChatGPT) before any schematic work starts.
**Not approved:** fabrication, ordering, or energizing anything.

## 0. Why R8
At 100 units, the R7I board costs about $17.8 per board at JLC (PCB + SMT, without U1). Adding the parts CNX fits by hand (4 relays, IRM-10, mains terminals, fuses) gives about **$38–45 per unit before the enclosure**, which is too high to sell. The cost drivers are:
- the on-board mains supply, relays and isolation;
- the 6-layer PCB with ENIG and filled vias (forced by JLC for 6 layers);
- two-sided assembly.

On 2026-12-21 the user (product owner) decided:
- the power supply moves off the board, and the system runs on **24 VDC**;
- the PCB becomes 4-layer;
- the boards talk to the server over a wired bus;
- SVC-100 R8 uses the **same bus protocol as SVC-200** (one product family).

## 1. Decisions

| ID | Decision | Source | Consequence |
|---|---|---|---|
| D1 | Supply is **24 VDC SELV**, from an external certified DIN-rail PSU (one PSU can feed several boards). No mains on the PCB | User 2026-12-21 | PS1, RV1, F1/F2, mains terminals and the 8.5 mm mains clearance rules are removed. The board becomes SELV-only |
| D2 | Outputs do **not switch loads**. They drive **contactor coils** | User 2026-12-21 | Load current and arc stay in the contactor |
| D3 | Contactor coils are **24 V AC/DC** (e.g. CHINT NCH8-Z 24 V AC/DC coil). The board drives them **directly from the 24 V rail**. No relays on the board | Claude proposal, accepted with D1 | K1–K4 (G5NB) are removed. 4 × 24 V coil-driver channels instead |
| D4 | MCU stays **ESP32 with Wi-Fi** (stand-alone single-room use). **No LAN** (WIZ850io / adapter dropped) | User 2026-12-21 | U2 family kept. Firmware architecture (Codex) largely reusable |
| D5 | Multi-board sites use a **wired RS-485 bus to the server**, **same protocol as SVC-200 (CNX RoomBus)** | User 2026-12-21 | SVC-100 and SVC-200 share the bus spec. This supersedes the earlier rule "keep SVC-200 / RoomBus development separate" for the bus protocol only. The two boards stay separate designs |
| D6 | PCB is **4 layers** | User 2026-12-21 | Target: JLC 4-layer standard process, no forced ENIG/POFV |
| D7 | Feature set: 4 output channels, **water meter** (pulse), **electricity meter** (Modbus RTU), **mmWave presence** sensor | User 2026-12-21 | See §3 |

## 2. Proposed block diagram (for review)

```
 24 VDC in (bus cable or local PSU) ──► reverse-polarity + TVS + fuse/eFuse ──► 24V_RAIL
     24V_RAIL ──► buck 3.3 V (AP63203 kept, Vin 3.8–32 V) ──► ESP32 / logic
     24V_RAIL ──► small buck 5 V ──► mmWave sensor, Modbus meter port supply (if needed)
     24V_RAIL ──► 4 × high-side coil driver (current-limited) ──► OUT1..OUT4 ──► contactor coils (A1) ; coil A2 → 0V
                    ▲ enable gated by the hardware keep-alive (R7I 74LVC1G123 concept) → all OFF if firmware stalls

 RS-485 #1  "RoomBus" (to server / other boards)   : 4-wire 24V, 0V, A, B ; termination + failsafe bias selectable
 RS-485 #2  "Meter"   (electricity meter Modbus)  : separate port so meter polling never loads RoomBus
 DI         water-meter pulse ×1–2 (+ spare DI)    : protected, debounced, 24 V tolerant
 UART       mmWave sensor (5 V supply, 3.3 V logic)
 Service    pogo-pad programming header (no USB-C, no CH340C on the product)
 HMI        SET button + status LED on board (R7I HMI board not carried over by default — to confirm)
```

## 3. Interfaces (draft)

| Port | Function | Notes / open points |
|---|---|---|
| J_PWR / RoomBus | 24 V, 0 V, A, B (2 × in/out for daisy chain) | Cable gauge vs voltage drop to be calculated once the coil current is known |
| J_OUT1..4 | Coil drive OUTx + 0V | Short-circuit protection to 0 V required (see S2) |
| J_METER | RS-485 A/B (+0 V) | Isolation not needed (SELV), but ESD/surge protection is |
| J_WATER | Pulse input(s) | Dry contact / open collector, wetting current from 24 V or 3.3 V |
| J_MMWAVE | 5 V, 0 V, TX, RX | Sensor model to be chosen (LD2410-class) |

## 4. Safety and robustness (the only parts that still need dedicated engineering review)
- **S1 Fail-safe outputs.** Carry the R7I principle over: outputs are OFF at reset, brown-out and firmware stall. The hardware keep-alive (monostable) gates the driver enables. Firmware F1–F3/F16 lessons apply.
- **S2 Output short circuits.** A low-side switch would turn the coil ON if the OUT wire shorts to 0 V. A **high-side driver with current limit and diagnostics** is proposed instead (e.g. TI TPS27S100 / Infineon BTS-class smart switch). A short to 24 V energizes the coil and cannot be prevented by the board: list it in the FMEA.
- **S3 Coil energy.** Inductive turn-off of 24 V AC/DC coils: smart switch clamp or external TVS. Needs the real coil data (S4).
- **S4 Contactor coil data (BLOCKER for sizing).** NCH8-Z 24 V coil: pull-in/hold power, inrush, whether it is electronic (AC/DC universal) and how it behaves on PWM/DC. This goes into the pending CHINT inquiry.
- **S5 Supply.** 24 V input: reverse polarity, surge/TVS, per-board fuse or eFuse, so one faulty board does not take down the bus PSU.
- **S6 Bus robustness.** RS-485 failsafe biasing, selectable 120 Ω termination, ESD/surge on A/B, behaviour when the bus or the server is lost: outputs go to a defined state, as RoomBus specifies.
- Mains safety now lives in the external PSU (certified) and the contactors (certified). The board's own certification scope becomes EMC + SELV. The assessor still confirms that scope.

## 5. What carries over from R7I
- ESP32-WROOM-32UE (external antenna), AP63203 3.3 V buck (input range covers 24 V), TLV803 supervisors, keep-alive monostable concept, THVD1406 RS-485, enclosure/DIN-rail work where the outline allows.
- Firmware (Codex): relay/output abstraction, keep-alive, Wi-Fi provisioning, MQTT contract. The bus layer is new: it follows the RoomBus spec.
- **Dropped:** PS1, RV1, F1/F2, mains terminals, K1–K4, the 8.5 mm MAINS clearance rules, the LAN adapter, USB-C + CH340C on the product, the DI optocouplers if every field input is SELV (to be confirmed per input).

## 6. Rough cost target (to be verified by the real BOM)
**$12–18 per board at 100 units** (4-layer, one-sided SMT if possible), plus the shared 24 V PSU and the contactors (which the customer installation needs anyway).

## 7. Open questions
1. **RoomBus specification**: document name, version and location (it lives in the SVC-200 project, not in this repo). The R8 schematic cannot fix the connector pinout, bus power or termination until it is read.
2. Is SVC-100 R8 a RoomBus **device** under a server/gateway only, or can it also act as a room master (like SVC-200)?
3. Contactor coil data (S4): CHINT model and coil variant to standardize on.
4. HMI: keep the separate HMI board, or a button + LED on the main board only?
5. Water meter: 1 or 2 pulse inputs? Electricity meter: model / Modbus map to support first?
6. mmWave sensor model and mounting: on the DIN board (inside the consumer unit it cannot see the room) or remote on a cable. A remote sensor is likely, which affects the connector and the cable length (UART vs RS-485).
7. Enclosure: same DIN housing as R7I or smaller.

## 8. R7I EVT order
- R8 removes the mains supply and the relays, which are the core of R7I. The R7I EVT would mostly validate firmware, which can also be done on a dev board.
- **Recommendation:** keep the R7I JLC order on hold (quote $345.74 for 5 main boards, not ordered, not in the cart) until the product owner decides.
- The JLC upload files and quotes are kept under `r7i/jlc_quote_2026-12-21/` for reference.

## 9. Next steps (proposed)
1. Independent review of this document.
2. Receive the RoomBus spec + contactor coil data.
3. R8 schematic (Claude, hardware) ↔ RoomBus/firmware interface spec (Codex).
4. Schematic review.
5. 4-layer layout.
6. Review.
7. EVT.
