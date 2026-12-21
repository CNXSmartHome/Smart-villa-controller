# R8-SCH-C6-A5 — Open-item register (2026-12-21)

Gates: A5 engineering = CONDITIONAL GO. Schematic freeze, production layout release, fabrication, energizing, fault injection, 230 VAC and production tag remain **NO-GO**. All A4 open items are kept until their acceptance criteria are met. Items closed or changed in A5 are marked.

| ID | Item | A5 state | Needs | Owner |
|---|---|---|---|---|
| D-01 | KA_ARM/KILL_N short | Connector short removed (guarded 2×34); AC trigger; LR-3; off-connector short = residual + PT-07 | Reviewer acceptance of residual | Reviewer |
| D-02 | Ground loss PCB A↔B | GND-referenced presence; partial-GND-contact case remains a gap | Reviewer decision on an extra ground monitor | Reviewer |
| D-03 | RoomBus safe state | REQ-RB-1 proposed; schematic follows it (UV only) | **PO + reviewer approval** | PO |
| D-04 | CMD↔CMD short | Connector short removed; pad/module short = residual (detected only) | Reviewer: accept, or require complementary command pairs | Reviewer |
| D-05 | Local rail recovery | Rail supervisors → TRIP; R-D05-1/2/3, OPEN-R1 | CHINT drop-out data; VT+ (T1); ECO-7 final | Claude / CHINT |
| ECO-4C | eFuse via UVLO | Drawn (candidate) | Focused review; PT-08 | Reviewer |
| ER-4b | Negative voltage on J_RB / OUT −0.3 V abs max | OPEN; options in ECO-4C | Design decision | Reviewer |
| ECO-3R r2 | FAULT conditioning + individual diagnostics | Concept | Revised focused review; DIAG_EN behaviour [VERIFY] | Reviewer |
| ECO-5R r2 / CB-1 | 3V3 OVP | Concept A (HV controller) / B (5 V buck + 40 V LDO), recommendation B | Focused review + part data | Reviewer |
| ECO-9R r2 / V-7 | RS-485 protection | Concept; bias resistors 0805 in A5, power vs miswire still open | Focused review, TBU data | Reviewer |
| ECO-7 / V-2 | Rail switch values | SOA case with load during ramp removed by EN_x; capacitive inrush 9–15 W ≤ 19.7 W envelope; Vth/Crss/Tj max [VERIFY]; REQ-RS-1 ≤ 100 ms proposed | DS38774 tables + B-3 | Claude / bench |
| ECO-10 | CNX footprints | Build sheet only; 0 generated | Manufacturer drawings for the missing fields | Claude |
| T1 | 1G14 VT+/VT−, gate tpd max | OPEN | Datasheet extraction | Claude |
| T2 | TPS4H160 FAULT in latch-off | OPEN | SLVSCV8E + B-7 | Claude |
| T3 | ESP32-S3 reset state of command pins | OPEN | Datasheet IO_MUX | Claude / Codex |
| T4 | ns-level bench | OPEN | B-13 (after approval) | Bench |
| S-01/04/05/08/09 | Latent SFL-path faults | Proof tests PT-01…04 defined | Reviewer acceptance of coverage | Reviewer |
| **T-FIT** | SVC-200 terminals in 6M | Plan T6 (BC 107,6 U22 + PTDA double connection): 40 positions / 80 connections at 92 % of vendor capacity; **not claimed as fit** | **PO: approve T6 as A6 baseline**; vendor STEP | PO / Claude |
| MECH-1 | Vendor CAD (housing, PTDA, PST) | Not downloaded (login-gated) | **PO: Phoenix account / approval** | PO |
| LC-1 | DIP access | **Done in schematic** (DIPs on PCB B); front-window placement pending CAD | CAD | Claude |
| LC-2 | ESP32 antenna in housing | Open | RF check | Claude / bench |
| PWR-1 | F1 vs 0.5 A/coil | OPEN (CHINT reply pending) | CHINT data | CHINT |
| PWR-2 | UV thresholds | OPEN | Review | Reviewer |
| ER-3, V-3, V-8a | From A3 | OPEN | Bench | Bench |
| THERM | Housing +7…+18 K (A4); A5 additions < 10 mW | Estimate | Layout + bench | Claude / bench |
| BOM-Q | Real quote: 79 / 101 lines priced as estimates | Estimate | JLC upload approval | PO |
| FW | FW-A4-1…8, FW-A5-1…6 | Handed off (§13, §14) | Codex | Codex |
| Bench | B-3…B-15 | Not started | Separate approval | PO |
