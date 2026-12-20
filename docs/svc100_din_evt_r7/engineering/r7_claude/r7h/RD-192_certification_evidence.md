# RD-192 — Certification evidence: PS1 (Mean Well IRM-10-5) and K1–K4 (Omron G5NB-EL)

Status: **evidence register updated. No gate is closed in this round.**
Rules: "ห้ามใช้ใบรับรองรีเลย์หรือ PS1 เป็นหลักฐานผ่านแบบเหมารวม" (do not use the relay or PS1 certificates as blanket pass evidence) and "ห้ามจ่ายไฟย้อนเข้าขาออก PS1" (do not back-feed the PS1 output).

## 1. Evidence register (status as of R7H)

| ID | Document | Source | Status in this package | Next step |
|---|---|---|---|---|
| EV-PS1-01 | **Mean Well CB Certificate DE 2-043198** (number cited by the user) | User/CTO | **CITED — PDF not in the project.** Not found online in 3 searches (Mean Well site, distributor archives such as Elmark, certipedia). Not verified. | Get the PDF from the user or from Mean Well and store it in `evidence/vendor/` with its sha256 |
| EV-PS1-02 | **Test Report CN244P0C 001** (cited by the user) | User/CTO | **CITED — not held.** The scope, standard edition and factory list are unknown | Request the full report (or at least the cover page, model list, factory list, critical components, conditions of acceptability) |
| EV-PS1-03 | IRM-10 SPEC file date **2025-08-08** | Mean Well / distributor copy | **HELD (datasheet only).** Read again this round. Safety standards: IEC 62368-1, **IEC 61558-1/-2-16**, UL 62368-1, TÜV EN 62368-1, **TÜV EN 61558-1/-2-16**. Withstand voltage I/P–O/P 4.2 kVac. **OVC: IEC/EN 61558 = OVC III up to 2000 m; 62368-1 = OVC II up to 5000 m.** Input 85–305 VAC | A datasheet is a manufacturer's claim, **not a certificate** |
| EV-PS1-04 | IRM-10 SPEC 2024-10-30 (older) | Distributor copy | Lists only 62368-1 / OVC II | Shows that older stock **does not** carry the 61558 approval |
| EV-PS1-05 | Mean Well PCN: "IRM-01…60 label adds TUV EN61558-1 (Suzhou plant), est. 2025.10–12" | meanwell.com | HELD | The approval is tied to the label and the factory, not to the part number alone |
| EV-K-01 | Omron G5NB-EL datasheet: reinforced coil–contact insulation, 6.0/6.0 mm, PD3, OVC III, 250 V, RT III, VDE 137575, "Satisfies EN61010 reinforced insulation" | Omron | HELD (datasheet) | The certificate itself is still needed (EV-K-02) |
| EV-K-02 | **VDE certificate 137575** with annexes | Omron | **NOT HELD.** Request drafted (below), **not sent** | Send once the user approves |

## 2. Applicability of IRM-10-5 to SVC-100 DIN (checklist for the assessor)

| # | Question | Evidence so far | Status |
|---|---|---|---|
| P1 | Does DE 2-043198 cover the exact model **IRM-10-5** (not only other IRM series)? | Unknown, no PDF | OPEN |
| P2 | Standard and edition: IEC 61558-1 (2017? 2019?) + 61558-2-16 (2009+A1:2013?). Does it match what the product needs (the product standard for the controller is EN 60730-1 / EN 60669-2-1 / 62368-1 — still to be settled in RD-195)? | Unknown | OPEN |
| P3 | **OVC III** at 2000 m (230 V permanent installation in a consumer unit) | Datasheet 2025-08-08 says OVC III for 61558. The certificate must confirm it | OPEN (datasheet-only) |
| P4 | Factory list: does it include **Suzhou**, which matches the PCN? | Unknown | OPEN |
| P5 | Is the 61558 approval on the label of the batch we buy? | Incoming-inspection rule from RD-174 (label shows TÜV EN 61558, or a date code after the change confirmed by Mean Well) | Rule in place. Must be checked on the real batch |
| P6 | Conditions of acceptability (ambient, mounting, input fusing, PCB spacing around the pins, PD) | Not held | OPEN |
| P7 | Are the input fuse (F1/F2 T3.15 A) and the MOV (RV1, 300 VAC) ahead of PS1 within Mean Well's conditions? | Not held | OPEN |
| P8 | **Back-feed into the output** (from the USB path, the jig, or +5V_FIELD) | Not addressed in the datasheet | OPEN → questions in §3 |
| P9 | The SELV on the board side still depends on the board's own creepage/clearance around PS1 (CAD screen ≥ 8.5 mm) | CAD only | CAD PASS-SCREEN (not a physical test) |

**Conclusion:** even with DE 2-043198 in hand, it only supports the PS1 component part of gate G-PSU. It does not cover the board, the installation or the whole product.

## 3. Back-feed into PS1 (board topology from the R7G netlist)

| Path | Board topology | Back-feeds the PS1 output? |
|---|---|---|
| USB power (J5) | +5V_PSU → **D1 B340A** (Schottky) → +5V. USB feeds +5V | **Blocked by D1.** Only D1 reverse leakage, into the **R2 1 kΩ** bleeder on +5V_PSU. Expected to be tiny (µA to sub-mA hot). To be measured on the bench |
| Production jig **T3 (R7G)**: 5.1 V into **TP3 = +5V_PSU** | Drives the PS1 output directly | **Yes — back-feed. Now prohibited.** Amended below |
| **+5V_FIELD** (J3, field 5 V) via **F5 PTC 0.1 A** to +5V_PSU | If a field device or installer connects an external 5 V supply to J3, it back-feeds PS1 through F5, up to the PTC trip current | **Possible in the field.** Needs (a) a Mean Well answer, (b) an installation/labeling rule, or (c) a hardware candidate (series diode on +5V_FIELD). Reported here only; **no hardware change in this round** (RD-183: report before changing hardware) |
| Relay coils | RLY_5V comes from +5V_PSU via Q8 | Coil flyback is clamped by D11–D14 into RLY_5V. No back-feed source |

### Questions for Mean Well (draft `MEANWELL-IRM10-QUESTIONS-R7H.txt`, **not sent**)
1. Send CB DE 2-043198 and report CN244P0C 001 (cover page, model list, factory list, critical components, conditions of acceptability).
2. Is IRM-10-5 approved to EN 61558-1/-2-16 at **OVC III** for every factory, or only units from Suzhou with the new label? Which date code is the first one?
3. **Back-feed:** what is the maximum DC voltage and current that may be applied to the output (+V/−V) with the input **unpowered**, and with the input powered? Is there an internal blocking device, and could back-feed damage the OVP zener or the controller?
4. Is an external 5.1 V applied to the output (for SELV production testing) allowed without mains on the input? If yes, give the limits.
5. Is reverse leakage current into the output from a Schottky OR-diode (µA–mA) acceptable over 85 °C?
6. Are there conditions for the input fuse/MOV and for the PCB spacing around the pins (PD2/PD3)?

## 4. Test plan that isolates PS1 (replaces R7G jig T3)

Rule: **no external supply is connected to TP3 / +5V_PSU while PS1 is fitted**, until evidence (EV-PS1 + a Mean Well answer to Q3/Q4) supports it.

| Step | Configuration | Method | Limit / record |
|---|---|---|---|
| T3a (staged) | PS1 **not fitted yet**. PS1 is THT and is fitted in the manual-assembly step (RD-194) | 5.1 V / 0.6 A limited into TP3 → check PSU_OK (TP25) high, USB_EN (TP26) low, PSU_SENSE (TP1) about 3.2 V, D1 forward | As in interface spec §3. Allowed because PS1 is not present |
| T3b (PS1 fitted) | PS1 fitted, **no mains, no supply on TP3** | USB on J5 only. Measure **TP3 (+5V_PSU) voltage only**, with the DMM in measure mode | TP3 < 0.2 V (D1 reverse blocking plus R2 bleeder). Record the value |
| T3c | PS1 fitted, mains | **NO-GO** in this round (230 VAC). Done later only at a qualified test house / safety bench after independent review | — |
| Field | Installation rule | Do not connect any external 5 V source to J3 "5V field". J3 5V is an output only (until the Mean Well answer or a hardware candidate) | Add to the installation instructions / label |

The R7G jig keeps its TP3 probe for **measurement only** (TP3 is in the probe drill table). The interface box must have **no** supply relay connected to TP3 in the PS1-fitted program.

## 5. Omron VDE 137575 — request (updated, **not sent**)
See `OMRON-VDE-137575-REQUEST-R7H.txt`. Added compared with R7E: the exact model -1A4-EL-HA DC5; the edition of EN 61810-1/EN 60335-1; whether "reinforced" applies to the **sealed** version at PD3/OVC III at 250 V; and whether the case-surface insulation to the outside parts (SELV / user-touchable) is also covered.
The rule stays: the relay case **may not** be treated as reinforced insulation to outside parts without evidence.

## 6. Gate impact
- G-PSU (PS1 insulation / OVC III): **OPEN.** Datasheet evidence only; certificate not held.
- G-RLY (relay coil–contact reinforced): **OPEN.** Datasheet only; VDE 137575 not held.
- New item **N-BF1**: +5V_FIELD back-feed into PS1. OPEN — needs a Mean Well answer or a hardware candidate.
- Production jig: T3 amended (RD-187 updated).
