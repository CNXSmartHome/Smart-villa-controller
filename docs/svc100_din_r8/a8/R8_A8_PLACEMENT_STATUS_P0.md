# R8 A8 — Placement status while P0 is open (reviewer item 9)

| | |
|---|---|
| Date | 2026-12-22 |
| Board files | `svc_pwr.kicad_pcb` / `svc_cpu.kicad_pcb` **unchanged in this round** (no footprint moved) |
| Coordinates | Read from the committed boards (KiCad absolute mm) |

Status: safety-critical placement and routing are **not frozen**.

## 1. Blocks affected by open P0 items: do not freeze; keep space reserved

| Open item | Parts (current position) | Finding from the preliminary placement | Reservation for the next placement pass |
|---|---|---|---|
| V-7 (RB/FA/FB protection) | Terminals J5 (173.2, 160.9), J6 (154.4, 160.9), J7 (135.5, 160.9). Series F3/F4 (191.6/196.5, 170.0), F6/F7 (184.3, 173.9/176.4). TVS D28–D34 at x 147–193 | **The series elements and TVS sit 20–60 mm from their terminals.** The auto-packer placed them by function zone, not by signal path. The protection must sit on the terminal side, before any other branch | Strip along the terminal edge, about y 150–158 behind J5–J7, for each bus in order terminal → series element → TVS → B2B. Size it for the largest candidate: TBU DFN, or 1206 PTC plus a larger TVS (SMB) if needed |
| V-7 (PCB B networks) | DIP SW4–SW6 (113–125, 106–119). R14–R25 0805 (108–137, 104–107). THVD2410 U4–U6 (143.7–159.2, 103.0) | The networks may change (AC termination, bias DNP, higher-power or fusible parts) | Keep a 2512-capable pitch and creepage around R14–R25. Keep the DIP area free for a larger 50–60 V switch |
| C9/C7 (power) | U2 TPS7B86 (182.9, 115.2). C10 (193.6, 124.5, bottom). C9 (187.7, 140.1). C7/C8 (191.0, 133.2) / (189.2, 135.9), bottom | **C10 sits about 14 mm from U2's OUT pin and C9 about 25 mm away.** TI asks for the output capacitor close to OUT with its ground direct to the device GND pin. C9 may change footprint (6.3×6 polymer) | Keep a zone of about 12 × 12 mm at U2 OUT/GND for C10 + C9. Keep C7/C8 at the LMR51610 output and U2 IN |
| DMPH6050SSDQ-13 (EVT part kept) | Q1 (181.7, 126.2), Q5 (111.2, 136.8), Q7 (119.0, 136.8) | No change. SO-8 footprint kept | — |

## 2. Unaffected blocks (placement may be refined in parallel)
These can be refined:

- ESP32-S3 with its antenna keep-out on the +X edge, USB-C service port, RTC + crystal (PCB B);
- B2B J8/J2 pin-1 alignment and the hole pattern, which stay **frozen** as B2B-1;
- TCA9555 I/O expanders, TPS4H160B output stages and their KEFA output terminals;
- the logic and supervisor cluster (fault latch, keep-alive, seen latches). Their **circuit** is safety-critical; only the grouping and decoupling proximity may be refined;
- LMR51610 buck loop (U1, L1, input and output capacitors), apart from the C7/C8 reservation.

In this round no moves were made. Placement work resumes in the next round after these reviews, inside the reserved zones above. Each move is followed by courtyard and DRC checks with the rules unchanged, and by a netlist/pad parity check.

## 3. Rules kept
- No DRC rule was changed and no ERC or DRC warning was suppressed.
- No "Update All Footprints from Library".
- No routing.
- PCB fabrication stays NO-GO.
