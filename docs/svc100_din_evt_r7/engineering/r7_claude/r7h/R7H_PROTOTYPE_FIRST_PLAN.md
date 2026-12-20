# SVC-100 DIN — Prototype First / Time to Market (R7H scope decision)

Decided by the user, 2026-12-21. This file sets the scope from now on.

## 0. Scope decision
- **Goal changes from "production optimisation" to "Prototype First + Time to Market".**
- **R7H is the last closure round for EVT.** It only closes the defects that block building and testing the prototype.
- **Frozen (not done in EVT):** new features, long-term cost reduction, a new LAN module design, and improvements that do not affect the prototype trial.
- **Architecture stays as is:** ESP32-WROOM-32UE-N4, IRM-10-5, G5NB × 4, keep-alive '123 + RLY_INH, the current 6-layer main board, HMI and LAN adapter.
- **Unchanged rules:** do not lower any safety requirement. Do not order PCBs, energize, or install at a site until approved. No production tag.
- **First target:** **5 EVT units**, built only after the design review and the required safety approval.

## 1. Prototype Release Blockers (by gate — each gate needs the previous one closed)

### Gate A — Design freeze → allowed to order 5 EVT boards (for SELV bench use only)
| # | Item | Status now | Owner | Closing evidence |
|---|---|---|---|---|
| A1 | **H1 relay gates on the HMI cable** — choose candidate C (J6.7–10 NC), tidy the RLY3/RLY4 routing, then DRC/ERC/copper diff/BOM integrity again and merge into the EVT baseline | Candidate ready (DRC 0 err, ERC 0). **Waiting for the user's decision** | User → Claude | Approved baseline + reports |
| A2 | **Independent review of the MAINS layout / insulation** (G1, G3, G6, G4-CAD, M1–M7) with written permission to fabricate an EVT | Pack ready (RD-195) | Independent assessor | Written report |
| A3 | Product standard + OVC confirmed (or the assessor accepts 8.5 mm as covering every case) | Not asked yet | Assessor | Written answer |
| A4 | DFM confirmed with the fab/assembler: 6 layers, 0.2 mm drill, via tenting at U2, **fiducials on the panel rails** (no layout change), double-sided SMT + THT | Not asked yet | User / assembler | Written DFM confirmation |
| A5 | PS1 purchase rule: accept only IRM-10-5 with the TÜV EN 61558 label (or a confirmed date code) | Rule in place | Purchasing | Photo of the label at incoming |
| A6 | Generate the factory package again from the frozen baseline + `bom_integrity` PASS + user approval before sending (RD-186) | Process ready | Claude → User | Approval |

### Gate B — SELV bench (USB/5 V, no mains, PS1 never back-fed)
| # | Item | Owner |
|---|---|---|
| B1 | Bench procedure T1–T3a (before PS1), T3b (PS1 fitted, measure TP3 only), T4–T12 without mains | Claude (doc) / bench person |
| B2 | Codex DIN firmware build (Wi-Fi variant) that passes F16 (target = esp32) | Codex |
| B3 | Codex FW-03 SELV bench evidence: default-off, EN inhibit, ARM edge loss, keep-alive tW 80–125 ms (if C13 spread is out of range → H3 becomes a blocker) | Codex + bench |

### Gate C — 230 VAC in the lab (by a qualified person, isolation transformer + RCD + enclosure)
| # | Item | Owner |
|---|---|---|
| C1 | PS1 certificate DE 2-043198 / report CN244P0C 001 held and checked P1–P7 (G5) | User / Mean Well |
| C2 | Omron VDE 137575, or the assessor accepts the relay data (G2) | User / Omron / assessor |
| C3 | **Firmware F1, F2, F3 closed** | Codex |
| C4 | Electric strength / insulation resistance on each unit before mains (G12, routine level) + IP20 test finger on 1 sample (G8) | Test house / qualified person |
| C5 | F1/F2 breaking capacity vs the installation point (G14) | Assessor |
| C6 | **Independent approval to energize the EVT in the lab** | Assessor |

### Gate D — Field pilot at a real site
| # | Item | Owner |
|---|---|---|
| D1 | G1–G14 closed by the assessor **for limited pilot use** (including G7 installation instructions, G10 screws, G11 GWT) | Assessor |
| D2 | Install by a licensed electrician. The board drives **contactors only** (within the relay rating), with RCD/MCB upstream and a manual bypass for every circuit | CNX |
| D3 | Pilot agreement with the site owner: prototype status, rollback, CNX contact, insurance/liability | User |
| D4 | Pilot firmware minimum: **Wi-Fi STA + provisioning (FW-05)** and **MQTT on a local broker (FW-07)**. Today Wi-Fi in the DIN firmware is still a stub (FW-01 audit), so this is required for the trial — it is not a new feature | Codex |
| D5 | Network security for the pilot: setup password, remote control off by default, broker on the site LAN only, nothing exposed to the internet. **F5/F6 become blockers if remote control over the internet is enabled** | Codex + CNX |
| D6 | Confirm **the single MQTT contract** for SVC-100 (StayLock `SVC-100-MQTT.md` v1.1, the user's decision of 8 Dec) against `docs/40_MQTT_CNX_INTEGRATION.md` in the firmware. If they differ, pick one before the pilot | Codex + User |
| D7 | J3 "5V field" is an output only — state it in the installation manual (M14). Mean Well's back-feed answer, if received, is attached | Claude |

## 2. Future Improvements (frozen — not done in EVT)
| Item | Reason it waits |
|---|---|
| Fiducials in the layout (M1) | Use fiducials on the assembler's panel rails for 5 units |
| New LAN module design, W5500 driver (FW-06), LAN variant | Stopped by the scope decision. The EVT is **Wi-Fi only**; the LAN adapter is not built |
| I2C expander on the HMI for the relay LEDs | Function only; candidate C turns those LEDs off |
| H2 coil-state LED (RLY_5V) | Not needed for the trial |
| H3 C13 → C0G | Only if the B3 bench shows tW out of range |
| Cost reduction (RD-186) | Not a goal at EVT |
| Full production jig (RD-187 fixture) | 5 units use a manual bench + checklist |
| Secure Boot / flash encryption / signed OTA / NVS encryption (F4a–F4f) | Needed for production. For the pilot, CNX updates firmware by USB on site |
| F7–F13, F15 (non-safety) | Codex fixes them as time allows; they do not block the trial. Exception: anything Codex judges safety-related |
| HA MQTT discovery / new features | Not added. HA uses manual MQTT entities |
| CE / NBTC / TISI for sale | After the EVT/DVT result |

## 3. EVT × 5 plan
- **Configuration:** main board **Wi-Fi variant** (LAN group DNP) + HMI board + R7G enclosure. No LAN adapter is built.
- **PCB:** order bare boards at the fab minimum (usually 5–10), assemble 5. SMT (both sides) at the assembler; THT by selective/hand soldering. **PS1 is fitted after T3a.**
- **Unit allocation:**

| Unit | Use | Gate before use |
|---|---|---|
| #1 | CNX SELV bench (hardware) → then 230 V lab | B → C |
| #2 | Codex firmware bench (SELV only) | B |
| #3 | **Safety sample** for the assessor / test house (hi-pot, IP20, may be destructive — not reused in the field) | A (send the sample) |
| #4 | Pilot 1: **Home Assistant** at a CNX site (office/test panel) | D |
| #5 | Pilot 2: **Smart Villa OS** in a non-guest area (e.g. pump / garden lighting through a contactor) | D |

- **Order of steps (relative time; real dates depend on the assessor and the fab):**
  1. Week 0: user decides A1. Claude merges candidate C → package ready. Send the pack to the assessor (A2/A3). Ask the assembler for DFM (A4).
  2. After the assessor allows the EVT: order PCB + PCBA (usually about 2–3 weeks for fab + assembly — confirm with the vendor).
  3. Boards arrive: Gate B (SELV bench), with Codex working on FW-05/FW-07 in parallel.
  4. Gate C → lab energization.
  5. Gate D → pilots #4/#5.

## 4. Market trial plan with Smart Villa OS and Home Assistant

### 4.1 Allowed to start now (no device)
- **Survey interest and needs** (questions in §4.3) with: hotel/villa owners (main target group), current HA customers, and Smart Villa OS customers or prospects.
- Channels: LINE OA @548wrpex, the CNX Smart Solutions Facebook page, existing customers' LINE, Smart Villa OS demos.
- **Communication rules:**
  - Say clearly that it is a prototype in development.
  - Do not claim certification or safety approval.
  - Do not promise a delivery date.
  - Price only as a range or the existing starting price.
  - Ask before taking pre-orders/deposits.
- Prepare a demo with **pictures/3D enclosure + a mock dashboard in HA/Smart Villa OS** (no real device), and show how it works with contactors.

### 4.2 Integration path for the trial (current architecture, no new features)
```
SVC-100 (Wi-Fi, MQTT) → site MQTT broker → Home Assistant (MQTT entities, manual config)
                                         → Smart Villa OS (through the existing HA bridge: HA = device layer, OS = business layer)
```
- The `svc` worker of Smart Villa OS (connects to a broker directly) stays off. Use the HA path that already runs on site.
- Relay → **contactor** → load, always. Manual bypass for every circuit.
- Each pilot has a log: uptime, Wi-Fi/MQTT dropouts, relay commands vs actual state, user feedback.

### 4.3 Customer survey (Thai, ready to use)
1. ประเภทธุรกิจ / บ้าน: โรงแรม · วิลล่า · รีสอร์ต · บ้านพักอาศัย · อื่น ๆ ___
2. จำนวนห้อง / จำนวนพื้นที่ที่อยากควบคุม: ___
3. ตอนนี้ใช้ระบบอะไรอยู่: Home Assistant · Smart Life/Tuya · ระบบ PMS ___ · ไม่มี
4. อยากควบคุมอะไรจากตู้ไฟ (เลือกได้หลายข้อ): ไฟ · แอร์ · ปั๊มน้ำ/สระ · ปลั๊ก · มิเตอร์ไฟ/น้ำ · อื่น ๆ ___
5. ความสำคัญ (1–5): ควบคุมผ่านแอปของแขก · เชื่อมกับระบบจอง/เช็คอิน · ประหยัดพลังงานอัตโนมัติ · ทำงานได้เมื่อเน็ตล่ม
6. ต้องการ LAN (สาย) หรือ Wi-Fi ก็พอ: ___
7. งบต่อจุดควบคุม (ช่วงราคา): < ฿3,000 · ฿3,000–5,000 · ฿5,000–8,000 · > ฿8,000
8. สนใจร่วมทดลองต้นแบบ (ติดตั้งโดยช่างไฟฟ้า, มีระบบสำรองแบบสวิตช์เดิม) หรือไม่: สนใจ · ขอดูผลก่อน · ไม่สนใจ
9. ช่วงเวลาที่อยากเริ่มใช้: 1–3 เดือน · 3–6 เดือน · > 6 เดือน
10. ชื่อ/ช่องทางติดต่อ (ยินยอมให้ CNX ติดต่อกลับ): ___

**Survey success measures:** at least 10 replies from the target group, ≥ 3 sites interested in a trial, and a list of the top 3 needs to compare with the EVT capability (Wi-Fi only, 4 relays, 4 DI, RS-485).

## 5. Roles
- **Claude:** A1 merge (after the user decides), A6 package, B1 bench doc, D7 installation manual, the assessor pack.
- **Codex:** B2/B3, C3 (F1–F3), D4 (FW-05 Wi-Fi + FW-07 MQTT), D5, D6.
- **User:** A1 decision, contacting the assessor/fab/vendors, approving sends/orders, the survey and pilot agreements.
- **Independent assessor:** A2, A3, C5, C6, D1.
