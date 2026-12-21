# R8-SCH-C6-A4 — Complete open-item register (2026-12-21)

Gates: A4 engineering = CONDITIONAL GO. Concept placement = GO. Schematic freeze, production layout, fabrication, energizing/fault injection, 230 VAC and production tag all remain **NO-GO**.

No item below is closed on CAD or AI evidence alone.

| ID | Item | State after A4 | Needs | Owner |
|---|---|---|---|---|
| ECO-3R | FAULT input conditioning redesign | Proposal written, not incorporated | Focused review | Reviewer → Claude |
| ECO-5R / CB-1 | Independent 3V3 OVP (< 3.6 V) | Proposal written; feasibility window 3.373–3.45 V is narrow | Focused review + part selection | Reviewer → Claude |
| ECO-9R / V-7 | RS-485 surge vs sustained DC miswire | Proposal (TBU + staged TVS) | Focused review, B-9/B-10 | Reviewer → Claude |
| ECO-4B | SHDN passive network | Implemented; worst case 17 mV margin (one Rpd open + 3V3 at 0.8 V) | TI: SHDN rising threshold max, I_SHDN max over temperature; bench B-6 | Claude / TI / bench |
| ER-4b | Negative voltage at 24V_RB | Unchanged | Design decision | Reviewer |
| ECO-7 / V-2 | Rail-switch dV/dt values, SOA over a conservative envelope, Tj, repetitive pulses, turn-off latency (≈ 10 ms τ) | Provisional values drawn (rail A and B) | Focused calculation A5 + B-3 | Claude |
| ECO-10 / FP | CNX footprint library (TPS26600, TPS4H160, terminals, DIP, B2B) | Not started | A5 | Claude |
| T1 | 1G14 VT+/VT− min/max, 1G08/1G11 tpd max at 3.3 V | Symbols in `eco1_timing_a4.py` | Datasheet extraction | Claude |
| T2 | TPS4H160 FAULT behaviour in THER=HIGH latch-off | Assumed latched; **not proven** | SLVSCV8E check + B-7 | Claude / bench |
| T3 | ESP32-S3 reset/strap state of pins 4–7, 24, 29, 30 | Not checked | Datasheet IO_MUX table | Claude / Codex |
| T4 | ns-level SFL behaviour on hardware | — | Scope test B-4/B-5 | Bench |
| S-01/04/05/08/09 | Latent single faults in the SFL path (PRE open, CLR stuck HIGH, PWR_OK stuck HIGH, blanking RC) | Listed in FMEA | Proof-test method decision | Reviewer |
| B2B-05 | Ground loss between PCBs keeps CPU_PRESENT HIGH | Listed | Reviewer decision on hardening | Reviewer |
| B2B-07 | KA_ARM ↔ KA_KILL_N adjacent pins | Argued safe by logic | Focused review of 1G123 clear vs trigger | Reviewer |
| B2B-MPN | 2×20 B2B pair, stack height | TBD | Mock-up with vendor STEP | Claude |
| **T-FIT** | **SVC-200 terminals do not fit one connection level in a 6M BC 107,6-class housing**: as drawn −59 mm; best case (twin-ferrule) −2.6 mm | Study only | **PO decision**: (a) two-level terminal housing family, (b) 3.5 mm pitch with proven ratings, (c) twin-ferrule with MPN data, (d) move daisy terminals off-board, (e) 7M/8M for SVC-200 | **PO** |
| LC-1 | RB/FA/FB DIP switches on PCB A are not reachable under PCB B | Found in mock-up | Move to PCB B front or cover slot (partition change A5) | Claude |
| LC-2 | ESP32 antenna keep-out and RF in housing | Concept only | RF check | Claude / bench |
| MECH-1 | Exact 6M housing, rib/holder/latch positions, plug overhang (2.27 mm clearance in mock-up) | Envelope only | Vendor STEP + plug drawing | Claude |
| PWR-1 | F1 4.5 A vs worst case: SVC-100 4×0.5 A = 3.44 A, SVC-200 6×0.5 A = 4.75 A (usable ≈ 3.0 A) | **OVER at 0.5 A/coil**; OK at 0.1 A/coil | CHINT coil data (email sent, message 1a2992264587cdb2, reply pending), fuse t–I curve, PSU coordination | Claude / CHINT |
| PWR-2 | UV thresholds (21.65 V max rising) | Unchanged | Review | Reviewer |
| ER-3 | TPS4H160 FAULT leakage unspecified | Unchanged | B-7 | Bench |
| V-3 | 74LVC1G123 K factor | Unchanged | B-4 | Bench |
| V-8a | THVD2410 V_OD at 3.15 V | Unchanged | B-5 | Bench |
| Nexperia | PMEG6010CEJ IR request | Sent (1a2992269c2a541d); no longer on the critical path (ECO-2 now logic OR) | Reference only | — |
| RTC-1/2 | Supercap DNP; I/O backfeed | Unchanged | PO / bench | PO |
| THERM | Thermal closure: estimate +7…+18 K housing rise; rail switch A local +26…40 K at 4×0.5 A | Estimate only | Layout + bench | Claude / bench |
| BOM-Q | Real quote: 68 (SVC-100) / 86 (SVC-200) parts priced as [ESTIMATE]; J_AUX LCSC code; series protection TBD | Estimate | JLC BOM tool (needs upload approval) | PO approval |
| FW | FW-A4-1…8, FW-X4-1…6, FW-REL/KA/PF from A3 | Handed off (§11–13) | Codex | Codex |
| Bench | B-3 … B-12 | Not started (energizing NO-GO) | Separate approval | PO |
