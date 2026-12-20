# RD-189 — Independent safety review: open issues, evidence and test plans

**This package is input for an independent assessor. Neither the AI review nor the CAD checks count as a safety approval or a certification.**

## 1. Open issues for the assessor (each with evidence)
| # | Issue | Evidence (repo paths under `docs/svc100_din_evt_r7/engineering/r7_claude/`) | Decision needed |
|---|---|---|---|
| A1 | Product standard and edition (IEC 60730-1 vs IEC 60669-2-1 vs other) | r7f/RD-178 Q0 | which standard |
| A2 | G5NB-EL as a certified component for reinforced insulation with 6.0 mm creepage (project 6.4 mm), PD 3 / OVC III rating | r7e/RD-168; RD-182 G2; Omron datasheet | accept / reject / conditions |
| A3 | Pollution degree inside the closed DIN enclosure (PD2 vs PD3) | RD-178 Q2 | PD |
| A4 | Off-board SELV near the relay coil end: J6, HMI harness, U2, U.FL (strict FAIL / Level-C PASS) | r7e/RD-167 §3; R7G mech `eval_r7g_*.json` | credit the sealed case or require a barrier/re-route |
| A5 | screw2 5.25 mm to the PS1 case | RD-167; RD-184 | credit the encapsulation or plastic screw/cap |
| A6 | PS1 IRM-10-5 at OVC III (61558 per datasheet), label/date-code condition | r7f/RD-174 | accept / conditions |
| A7 | RV1 TMOV14RP300E as surge argument; drill change (RD-180) | r7f/RD-175, r7g/RD-180 | accept |
| A8 | F1/F2 breaking capacity 1.5 kA vs prospective short-circuit current in the target installation | RD-182 G14 | accept / need upstream MCB coordination statement |
| A9 | Materials: GWT/GWFI of terminals, fuse holders, enclosure (EVT print is not the final material) | RD-182 G11 | material spec |
| A10 | Field-wiring segregation and installation instructions (J1 MAINS vs J2/J3 SELV) | RD-182 G7 | wording / barrier |
| A11 | Functional safety of relay control: two-barrier inhibit (gate pull-downs + RLY_ARM keep-alive + EN), firmware Class B/C under 60730-1 Annex H? | `docs/SVC100-HARDWARE-INTERFACE.md` §4, §13 (F1–F4), §14 H1 | class and required measures |
| A12 | HMI cable carries relay gate signals (H1): adjacent-wire short can partially drive another relay | interface spec §14 | accept with FMEA / require a series resistor or buffer |
| A13 | Security of remote relay control (MQTT, Web UI, OTA integrity), where the standard or the RED cybersecurity requirements apply | interface spec §13 F1, F4–F6 | applicable requirements |
| A14 | Radio: TX ceiling 15 dBm, country TH, antenna gain assumption 3.0 dBi | r7f/RD-177 | test plan acceptance |

## 2. EVT test plan (staged, see also r7f/RD-179 §5)
| Stage | Content | Who | Gate before it |
|---|---|---|---|
| E0 | Incoming inspection: bare board vs Gerber (holes incl. RV1 1.1), relay MPN/VDE mark, PS1 61558 label | engineering | approved fab order |
| E1 | SELV assembly only; jig tests T1–T15 (RD-187) | engineering | E0 |
| E2 | Keep-alive and inhibit timing on the bench (t_W, release time, EN inhibit, fault injection) | engineering + Codex | E1 |
| E3 | Fit MAINS parts; insulation resistance and electric strength on every EVT unit | qualified lab or trained person, interlocked station | **independent safety approval** |
| E4 | First mains power-up via isolating transformer + RCD, enclosure closed, no load | qualified person | E3 pass |
| E5 | Load tests 4 × rated, temperature rise, endurance sample | lab | E4 |

## 3. Electrical safety type tests (to be fixed by the assessor)
- Creepage/clearance measurement on samples, including relay case/terminals and the PS1 case.
- Electric strength: MAINS ↔ SELV/accessible parts, reinforced level per the chosen standard. Insulation resistance before and after humidity conditioning.
- IP20 / test finger on all openings (USB, RJ45, terminal windows, vents, LAN blank insert).
- Temperature rise at 4 × rated load at maximum ambient; relay, terminal, PCB, PS1 hot spots.
- Abnormal operation:
  - relay contact welded (de-energise path);
  - PS1 output short;
  - RV1 at end of life (thermal disconnect);
  - fuse operation;
  - USB back-feed.
- Glow-wire / ball pressure on parts supporting MAINS; marking and instructions.

## 4. EMC plan (pre-scan in EVT, accredited lab in DVT)
| Test | Standard (typical, assessor/lab to confirm) | Level (typical) | Notes |
|---|---|---|---|
| Conducted emission | EN 55014-1 / EN IEC 61000-6-3 or the 60730-1 EMC annex | Class B | mains port, relays switching |
| Radiated emission | idem, 30 MHz–6 GHz | Class B | Wi-Fi off and on, LAN variant |
| ESD | IEC 61000-4-2 | ±4 kV contact, ±8 kV air | front, terminals, USB, RJ45 |
| Radiated immunity | IEC 61000-4-3 | 3–10 V/m | relays must not change state |
| EFT/burst | IEC 61000-4-4 | ±1–2 kV mains, ±0.5–1 kV signal | criterion: no relay chatter |
| Surge | IEC 61000-4-5 | ±1 kV L–N, ±2 kV L–PE (installation class 3) | RV1 + PS1 |
| Conducted immunity | IEC 61000-4-6 | 3–10 V | DI/RS-485 cables |
| Dips/interruptions | IEC 61000-4-11 | per standard | relays de-energise safely, no false ON |

**Pass criterion common to immunity tests:** no unintended relay energisation; outputs return to commanded state; no reset loop.

## 5. RF plan
- Conducted and radiated tests as r7f/RD-177 §4.
- ETSI EN 300 328 (2.4 GHz wideband) and EN 301 489-1/-17 if the CE route is used. For Thailand, the NBTC 2.4 GHz RLAN technical standard (100 mW e.i.r.p.).
- Confirm the actual antenna gain from the antenna datasheet in the BOM.
- Measure e.i.r.p. in the closed enclosure on a DIN rail, including in a metal consumer unit.

## 6. ESD/handling (production)
ESD-safe assembly. CH340/USB and RS-485 ports protected by USBLC6-2 and SM712. The production jig grounds GND first.

**Fabrication, physical energisation and 230 VAC remain NO-GO until the independent engineering and safety review is complete.**
