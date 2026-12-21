# R8 ↔ CNX RoomBus V1 — Reconciliation (reviewer decision 8)

**Source checked:** `SVC-200-development-starter.zip`, Revision 0.1, 2026-12-15, "DESIGN DRAFT / LOW-VOLTAGE ONLY".
- SHA-256 of the received ZIP: `3c4a51d6572272da11816b9a30004f7e945662a313b5f5d85df669882127c787`.
- Files: README.md, docs/01-system.md … 06-claude-brief.md, prototype/roombus.py, tests/test_roombus.py, TEST-RESULTS.txt.
- **Reference tests re-run by Claude: 9/9 PASS** (Python 3.13, standard library only, run in an isolated interpreter: `test_crc, test_roundtrip, test_corrupt, test_truncated, test_ack, test_other_address, test_overflow, test_led, test_16_nodes`). As the ZIP itself states, these are codec/model evidence only, not gate closure.
- The ZIP is not copied into this repository; this file records its hash and findings.

**Decisions applied [APPROVED]:** RoomBus V1 is the baseline. **RCU = Master per room.** Modbus RTU does **not** replace RoomBus. Field Bus A/B stay Modbus RTU / tested proprietary. The V1 wire protocol is **not changed silently**; every difference is listed below.

## 1. Physical layer — R8 hardware vs V1
| # | V1 requirement (02-roombus / 03-hardware) | R8 hardware (v3–C6) | Result |
|---|---|---|---|
| P1 | RS-485 half duplex, 115 200 8N1; fallback 38 400 for a whole segment | THVD2410 (500 kbps max per TI datasheet), UART1, DE by RTS | **OK** |
| P2 | Dedicated master polling, no unsolicited slave TX; one outstanding transaction | RCU firmware (Codex) | OK (firmware) |
| P3 | Termination at physical ends only; one bias network | per-port DIP 120 Ω + bias, default OFF; bias "only at the master" | **OK** — set: RCU end = termination ON + bias ON; far end node = termination ON |
| P4 | A/B naming varies by vendor: verify polarity | — | add silkscreen "A(+) / B(−)" and a polarity check in the EVT test |
| P5 | Connector 1 +24 V, 2 0 V, 3 A, 4 B, keyed, labelled; **no RJ45 power** | J_RB (24V, 0V, A, B) | **OK** — fix pin order exactly 1-2-3-4 as V1; keyed pluggable 5.08/3.81 [VERIFY MPN] |
| P6 | Common reference for non-isolated segment; isolated design pending | common 0 V, non-isolated; isolated repeater accessory for inter-building | OK |
| P7 | No passive star, short stubs | installation guide | OK |
| P8 | Reply start ≤ 3 ms, frame complete ≤ 10 ms, inter-byte timeout 2 ms | hardware DE by UART RTS (no software turnaround) | OK; scope validation at EVT |
| P9 | **Bus supply separately protected so a bus short cannot reset the controller**; RCU supplies switches/display/sensors (03-hardware power allocation: 6 × SW4 0.8 W, display 6 W, 2 sensors 1.5 W, 2 curtain logic 2 W) | v4 §9: bus 24 V pin **pass-through only**, bus-powered option DNP | **CONFLICT → RB-04** |
| P10 | USB programming not whole-room supply; no back-feed in any power state | native USB powers only the ESP32 side? [VERIFY]: USB VBUS must not feed 3V3 rail when 24 V absent | add VBUS → 3V3 blocking (Schottky/ideal diode) or document "USB service only with 24 V present" — **schematic review S6** |
| P11 | Hardware ARM + **external watchdog**, driver default OFF | hardware keep-alive (2 monostables) = output ARM; MCU reset by TLV803 (supervisor, no watchdog) + ESP32 RWDT/TWDT | **GAP → RB-05** |
| P12 | Test points: all rails, reset, bus DE/TX/RX, arm, outputs | — | add to schematic checklist |

## 2. Link layer — V1 vs earlier R8 proposal
| # | Item | V1 | R8 v3 §4.4 (withdrawn) | Action |
|---|---|---|---|---|
| L1 | Framing | SOF A5 5A, version 1, dst, src, opcode, seq u16 LE, len ≤ 64, CRC-16/MODBUS over version…payload | Modbus-RTU framing | **V1 governs**; v3 §4.4 withdrawn (done in v5) |
| L2 | Addressing | 0 master, 1–247 nodes, 248–255 reserved, no broadcast | — | V1 |
| L3 | Events | POLL_EVENT peek + ACK_EVENT; dedup UID + boot_id + event_id; queue 32; no presses synthesized on reconnect | — | Codex codec/event queue/ACK/dedup (handoff v4) |
| L4 | Actuator commands | absolute/idempotent, never toggle | — | matches R8 output policy |
| L5 | Timing budget | 16 nodes ≈ 77.8 ms polling, p95 < 100 ms target (not verified) | — | measure at EVT (G1) |

## 3. System-level differences (for Product Owner — no function added by Claude)
| # | V1 (2026-12-15) | R8 (PO/reviewer-approved 2026-12-21) | Note |
|---|---|---|---|
| RB-01 | ESP32-S3 N16R8 target | **N8** | R8 decision D4 stands; firmware size to be checked against 8 MB (OTA dual image) [Codex] |
| RB-02 | Ethernet + Wi-Fi (W5500 candidate) | **no LAN**, Wi-Fi only | R8 decision D8′ stands |
| RB-03 | 8 dry-contact DI + 2 pulse DI; 8 driver outputs on the RCU | Core: keycard + 4 wall DI + 2 water pulse (PCNT) [v3]; outputs 4 (Core) / 8 (Core + Expansion) | SVC-200 = Core + Expansion has 8 outputs ✓. DI count differs (5 vs 8): **PO to confirm** whether 5 local DI is enough when RoomBus wall switches (SW4) carry the room buttons |
| RB-04 | RCU powers the RoomBus (~17.8 W of nodes at 24 V ≈ 0.74 A) with separate protection | pass-through only | **Proposed fix:** RCU-end bus feed through an eFuse with current limit and reverse blocking (candidate TI TPS1663 class, 4.5–60 V, adjustable limit [VERIFY MPN, stock, cost ≈ $1–1.5]), limit ≈ 1.2 A; a bus short trips the eFuse, not the controller. PSU: Option B 0.55 A + bus 0.74 A ≈ 1.3 A → 24 V **60 W** class (matches V1's 60 W candidate). **Needs PO/reviewer approval (not added yet)** |
| RB-05 | External supervisor/**watchdog** | TLV803 supervisor only; output keep-alive is hardware | Proposed: keep-alive already forces outputs OFF on firmware stall (V1's safety intent). For MCU reset, ESP32 RWDT/TWDT. If the reviewer requires an external watchdog that resets the MCU: TPS3431-class (≈ $0.5) on the same KA_ARM signal — **reviewer to decide** |
| RB-06 | 100 rooms = independent RCUs; northbound MQTT TLS; no RoomBus to the server | R8 early idea "bus between boards and server when several are used" | **V1 governs:** board ↔ server is MQTT over Wi-Fi; RoomBus stays inside one room. PO to confirm |
| RB-07 | Which product is the RCU | SVC-100 (Core) or SVC-200 (Core + Expansion) | Both are RCU = RoomBus master of their room; one RCU per room |

## 4. Status
- Physical layer: compatible except **RB-04** (bus power) and **RB-05** (watchdog) → recorded as schematic-review items S1/S7; no wire-protocol change.
- Codex can implement the V1 codec now (handoff v4).
