# R8-SCH-C6-A6 — Open-item register (2026-12-21)

**Gates.** A6 engineering = CONDITIONAL GO. Schematic freeze, production layout release, PCB fabrication, energizing, fault injection, 230 VAC and production tag all remain **NO-GO**. Earlier open items stay open until their acceptance criteria are met.

| ID | Item | A6 state | Needs | Owner |
|---|---|---|---|---|
| D-01 | Off-connector ARM/KILL short; negative transient footnote | Open | LR-3 + PT-07 rev; TI footnote | Reviewer / Claude |
| D-02 | Ground loss | A5 claim corrected. GSENSE detector (≤ 0.404 V) drawn. Partial-contact residual remains | Reviewer acceptance; TPS3700 pinout + tPHL at 3.3 V [VERIFY]; PT-11 | Reviewer / Claude |
| D-03 / REQ-RB-1 | RoomBus behaviour | Accepted with conditions; schematic aligned | Short-energy decision (circuit-breaker mode) | Reviewer |
| D-04 | CMD↔CMD prevention | D-04a complementary pairs evaluated; not drawn (moves WATER1/2 and UART0) | **PO + reviewer decision** for A7 | PO / Reviewer |
| D-05 | No automatic regain | Seen-latches drawn. R-D05-1 (CHINT drop-out); supervisor tPD [VERIFY] | CHINT data; B-14 | Claude / CHINT |
| ECO-4C | eFuse | Negative voltage (ER-4b), divider faults, backfeed, short energy open | Review | Reviewer |
| ECO-5R r3 / CB-1 | OVP | Option B + TPS3700 OV → BUCK_EN; LDO-short exposure (a)/(b)/(c) | Reviewer decision | Reviewer |
| ECO-3R r3 | FAULT conditioning | Concept; field proof-test not possible | Reviewer | Reviewer |
| ECO-9R r3 / V-7 | Bus protection | Concept; bias default OFF proposed | TBU data, review | Reviewer |
| ECO-7 / V-2 | Rail switch | Provisional; repeated pulses depend on FW-A5-5 | DS38774 tables, B-3 | Claude / bench |
| ECO-10 | CNX footprints | 5 PST footprints generated from Phoenix data. ICs, B2B and older terminals not yet. Footprint-load check pending | Drawings; board sync | Claude |
| **MECH-1 / T6 fit** | Vendor CAD | Not done | **PO: provide downloaded Phoenix STEP files** (BC 107,6 UT/OT U22, PTDA 2,5/x-5,0, PTDA 1,5/x-3,5, PST 1,3/x-5,0, PST 1,0/x-3,5) | **PO** |
| REQ-T6-1 | J_PWR maximum loop-through current ≤ 7.5 A | Proposed | PO | PO |
| COST-T6 | T6 adds about +$21 (SVC-100) / +$28 (SVC-200) per unit at 100 pcs [ESTIMATE] | Estimate | **Phoenix / distributor quote**; PO awareness | PO |
| BOM-Q | 94 / 123 lines priced as estimates | Estimate | JLC + Phoenix quotes (upload approval) | PO |
| PWR-1 | F1 vs 0.5 A per coil | Open | CHINT | CHINT |
| T1 / T2 / T3 / T4, ER-3, V-3, V-8a, PWR-2, RTC-1/2, LC-2 | Carried over | Open | As before | — |
| SHLD | Shield bonding of field buses (position 4 NC on PCB) | New [REVIEW] | Decision | Reviewer |
| FW | FW-A4/A5/A6 | Handed off (§13–15) | Codex | Codex |
| Bench | B-3 … B-15, PT-01 … PT-11 | Not authorised | Separate approval | PO |
