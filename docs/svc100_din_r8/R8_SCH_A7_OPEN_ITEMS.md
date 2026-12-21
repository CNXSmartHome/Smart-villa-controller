# R8-SCH-C6-A7 — Open-item register (2026-12-22)

Gates: A7 engineering = CONDITIONAL GO. Schematic freeze, production layout release, PCB fabrication, energizing, fault injection, 230 VAC and production tag remain **NO-GO**. All earlier items stay open until their acceptance criteria are met.

| ID | Item | A7 state | Needs | Owner |
|---|---|---|---|---|
| D-02 | Ground integrity | Static LOW margin only 66 mV at the detector maximum (25 °C VOL); dynamic window ≤ ~20–30 µs; "always trips first" claim withdrawn | ESP32 VOL over temperature; TPS3700 tPHL at 3.3 V; driver-IN RC decision; B2B contact R; **B-16** | Claude / Reviewer |
| D-05 | Seen-latches | Analysed; metastable missed-latch residual | LVC tpd min; **B-14** | Claude / Reviewer |
| ECO-4C | Circuit breaker (drawn, candidate) | tCB / fast-trip typical only; 0.25 J / 0.46 W are estimates | TI data or **B-17** | Reviewer / TI |
| D-04a | Command encoding | Contention ~1.7 V (typ drive) → both encodings uncertain; B2B 2×42 does not fit; parity option (b) proposed | Reviewer decision; pulse-counting study if WATER moves | Reviewer |
| ECO-5R | OVP | Option B + TLV431 fast clamp + TPS3700 cutoff/latched crowbar (feasibility) | Part sizing, LMR51610 current limit, **B-18** | Claude / Reviewer |
| PT-07 | Production only | KA_CLR gate common to two inhibits → jig keeps 24V_RAIL off | Reviewer | Reviewer |
| SHLD | Shield strategy | Single-point external bonding + optional RC pad (DNP) | Reviewer; EMC tests | Reviewer |
| ECO-3R | FAULT conditioning | TCA9555 abs max 6 V corrected; leakage [VERIFY] | Datasheet | Claude |
| ECO-9R / V-7 | Bus protection | Per-state table; CM/DM 24 V does not trip (relies on ratings); bias OFF required | TBU data | Reviewer |
| ECO-7 / V-2 | Rail switch | Repetitive stress hardware-bounded ≤ 0.21 W | DS38774 tables, B-3 | Claude |
| ECO-10 | Footprints | 5 PST footprints load-checked with kicad-cli 7; KiCad-10 GUI load and ICs/B2B pending | Drawings; GUI check | Claude / PO |
| **MECH-1** | Vendor STEP fit | **Not done — no STEP files received** | **PO: provide downloaded STEP (Phoenix and/or KEFA)** | **PO** |
| **TERM-SEL** | Terminal family for EVT layout | Phoenix T6 reference vs KEFA two-level candidate | **PO decision** + quotes | **PO** |
| COST | PCBA targets | Met for PCBA in both families [ESTIMATE]; with plugs, only KEFA meets | Quotes (LCSC, Phoenix) | PO |
| REQ-T6-1 | J_PWR loop-through | Withdrawn; EVT external distribution (schematic text) | Installation guide | Claude |
| Carried | T1–T4, ER-3, ER-4b, CB-1, V-3, V-8a, PWR-1, PWR-2, RTC-1/2, LC-2 | Open | As before | — |
| FW | FW-A4…A7 | Handed off §13–16 | Codex | Codex |
| Bench | B-3…B-18, PT-01…PT-11 | Not authorised | Separate approval | PO |
