# EVT-R7C C5: regulatory requirements to prepare (Thailand first)

**Scope:** this is a preparation list, not a determination. Classifications marked "to confirm" must be confirmed with NBTC, TISI or an accredited lab before any claim is made. Desk review only; sources checked 2026-12-20.

**Product:** SVC-100 DIN, a DIN-rail room controller.
- Supply: 230 VAC via PS1, MEAN WELL IRM-10-5.
- Outputs: 4 relay outputs at 230 VAC, G5NB.
- Interfaces: SELV inputs, RS-485, USB-C (service), optional Ethernet, Wi-Fi/BLE through the ESP32-WROOM-32UE with an external antenna.
- Installed inside a consumer unit (distribution board).

## 1. Product classification (to confirm)

| Question | Working answer | Why it matters |
|---|---|---|
| Primary safety standard | **IEC 60730-1 (+ IEC 60730-2-x if one applies)**, automatic electrical control for household and similar use. Already the project's "primary candidate" (RD-27). Alternative: IEC 62368-1 if treated as ICT equipment. | Sets the creepage, clearance, solid insulation, glow-wire and EMC route |
| Radio | Wi-Fi 2.4 GHz + BLE (ESP32 module) | NBTC TS 1035-2562 |
| TISI mandatory? | Not found among the mandatory product lists reviewed (TIS 62368-1 covers 20 named AV/ICT products; switches TIS 824; distribution boards became mandatory from 1 Oct 2025). **To confirm with TISI**, by HS code and product description. | If mandatory: a TISI licence before sale; factory audit for local manufacture |
| Distribution-board interaction | The device is installed inside a consumer unit, which is now a mandatory TISI product | Ask the CU maker / TISI whether adding the device affects the board's certification; affects installation instructions |

## 2. Electrical safety (prepare)
- **Standard:** IEC 60730-1:2024 (and Part 2 if applicable). Test report from an ISO/IEC 17025 lab (CB scheme preferred). The same report serves the NBTC SDoC safety requirement (section 4).
- **Inputs from the design file:**
  - insulation assessment (`INSULATION-ASSESSMENT-R7C.md`): F1, F2, F4, F5 and F6 must be closed first;
  - creepage/clearance table;
  - critical components list: PS1, K1–K4, F1/F2, RV1, J1, enclosure material, PCB laminate (CTI, flammability), with their certificates;
  - glow-wire / flammability of the enclosure;
  - heating test plan (relays at 5 A, PS1);
  - abnormal operation (relay welded, RV1 end-of-life, PS1 short);
  - marking and instructions: the MAINS warnings exist on the PCB silkscreen; product label and manual still to do.
- **Declaration items for IEC 60730:** type of action, pollution degree (PD2 assumed), OVC III, rated impulse voltage, software class (if the control has a safety function: relay inhibit / watchdog), mounting (DIN rail in an enclosure).

## 3. EMC (prepare)
- If IEC 60730-1 is the route, use its EMC annex. Otherwise use the generic standards: IEC/EN 61000-6-1 (immunity, residential) and IEC/EN 61000-6-3 (emission).
- Radio-specific EMC: **ETSI EN 301 489-1 / -17**.
- Tests to plan:

| Test | Standard |
|---|---|
| ESD | IEC 61000-4-2; plan already in `RD-154-optionC-EVT-acceptance.md` |
| Radiated immunity | IEC 61000-4-3 |
| EFT / burst on AC and on the relay outputs | IEC 61000-4-4 |
| Surge 1 kV L-N / 2 kV L-PE | IEC 61000-4-5 |
| Conducted immunity | IEC 61000-4-6 |
| Voltage dips | IEC 61000-4-11 |
| Conducted and radiated emissions | CISPR 32 / CISPR 14-1 per the chosen route |
| Relay switching clicks | CISPR 14-1 discontinuous disturbance, if applicable |

- Thailand: mandatory EMC TIS only for listed products (to confirm). The CE/FCC EMC reports can feed the NBTC SDoC package.

## 4. Radio: NBTC SDoC
- **NBTC TS 1035-2562** (2.4 / 5 GHz radiocommunication equipment) → **SDoC** route.
- WLAN 2.4 GHz limit: 2400–2500 MHz, **100 mW** e.i.r.p.
- **Applicant:** a Thai juristic person. That is CNX Smart Solutions Co., Ltd. after DBD registration completes.
- **Evidence to prepare:**
  - RF test report to EN 300 328 v2.1.1+ or FCC 15.247, on the **finished product** with the final antenna;
  - re-use of the module reports is possible only within the grant's antenna conditions (C4);
  - **electrical safety test report** — NBTC now asks for one for 2.4/5 GHz devices;
  - EMC report (EN 301 489-1/-17);
  - RF exposure (EN 62311 / EN 62479);
  - photos, user manual, label.
- **Firmware:** TX power must not exceed the module's certified table (lock the PHY init data and country code TH).

## 5. Order of work (proposal)
1. Close insulation findings F1–F6 and the antenna HOLD (C4).
2. Freeze the BOM, including the enclosure material.
3. Make a DVT sample, built by an assembler, with no external design-file upload until it is approved.
4. Safety pre-scan and EMC pre-scan at a Thai or regional lab.
5. Full IEC 60730-1 + EMC + RF reports.
6. NBTC SDoC.
7. TISI determination (licence if mandatory).

**Nothing in this document is a compliance claim.** PCB fabrication, external uploads and energisation remain NO-GO.

## Sources
- NBTC TS 1035-2562 SDoC route and 100 mW limit: https://www.spilma.com/en/guides/thailand-nbtc-certification ; IEEE 802.18-25/0113: https://mentor.ieee.org/802.18/dcn/25/18-25-0113-00-0000-overview-of-nbtc-standards-and-conformity-assessment.pdf
- NBTC safety-report requirement: https://www.vista-compliance.com/news/newsposts/2026/newspost260526
- TISI mandatory lists: https://emerhub.com/thailand/tisi-certification-in-thailand/ ; https://www.deemedconsulting.com/thai-tisi ; TIS 62368-1 product list: https://www.zrlklab.com/en/show-99-1606.html
- Relay data: Omron G5NB datasheet (EN 61010 reinforced, 6.0 mm creepage/clearance, sealed type)
