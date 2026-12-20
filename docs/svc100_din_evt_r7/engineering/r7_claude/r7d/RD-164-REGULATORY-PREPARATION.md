# RD-164: regulatory preparation (Thailand), scope from official documents

Scope statements below are taken from **official NBTC / TISI pages** (retrieved 2026-12-20). Where an official page does not settle a point, it is marked **TO CONFIRM**. Nothing here is a compliance claim.

## 1. NBTC (radio), official

| Point | Official source | Finding |
|---|---|---|
| Applicable technical standard | NBTC standards list (standard.nbtc.go.th / standard1.nbtc.go.th) | **กสทช. มท. 1035-2562 (2.4/5 GHz)** |
| Route and limit | NBTC "ยื่นแบบรับรองตนเองของผู้ประกอบการ (SDoC)" page | WLAN 2.4 GHz (RLAN) 2400–2500 MHz, **100 mW e.i.r.p.**, filed as **SDoC** |
| Who files | same page | a juristic person via the NBTC DATA PORTAL, after registration and identity proof with a DGA Digital ID; company certificate **not older than 90 days**; **one application per model** |
| Test reports to attach | same page | **full reports only**: RF test report; **electrical safety test report (as applicable)**; EMF or SAR report (as applicable) |
| Thai labs named on the page | same page | NBTC Testing (NBTC's own lab), **PTEC**, **EEI** |
| Fee / validity | same page | 450 THB + VAT; no expiry |
| Lab accreditation / foreign reports | not stated on the page | **TO CONFIRM** in the underlying NBTC notification |
| Bluetooth LE | page lists Bluetooth 2.4 GHz devices, standard not shown | **TO CONFIRM** whether BLE is covered within the same TS 1035 SDoC |

**Consequences for SVC-100**
- CNX Smart Solutions Co., Ltd. must be registered (DBD) **before** filing.
- The RF report must be on the **final antenna configuration** (RD-162).
- Mains-powered → plan the electrical safety report together with the RF report.

## 2. TISI (product standard), official

| Point | Official source | Finding |
|---|---|---|
| Distribution boards for ordinary persons | TISI licence database (a.tisi.go.th), TIS 1436 Part 3-2564 (IEC 61439-3:2012) | **Mandatory from 1 Oct 2025** (ministerial regulation, Royal Gazette vol. 142 part 25 Kor, 180 days after 4 Apr 2025) |
| Electronic control devices / HBES-BACS switches | TISI database, **TIS 60669 Part 2(1)-2567** (IEC 60669-2-1) | listed as **general (voluntary)** standard, electrical appliances group; scope covers electronic switches and HBES/BACS switches for AC |
| SVC-100 itself on the mandatory list? | the official mandatory-list page could not be read in this session | **TO CONFIRM** by written TISI enquiry (product description + HS code). Current working assumption: not on the mandatory list. |
| Effect of installing SVC-100 in a TIS 1436-3 board | not addressed by the sources found | **TO CONFIRM** with TISI and the board maker. It affects installation instructions and the board's licence conditions. |

## 3. Test plans (to prepare; none executed)

### 3.1 Electrical safety
- **Standard (working):** IEC 60730-1 (TIS 60669-2-1 / IEC 60669-2-1 as a candidate if classed as an HBES/BACS switch). The assessor and lab fix the final choice.
- **Tests:** marking; protection against electric shock (accessible parts, test finger); insulation resistance and dielectric strength (reinforced MAINS → SELV); creepage and clearance (with the RD-160/RD-161 tables); heating (relays at rated load, PS1, terminals); abnormal operation (relay contact welded, RV1 end of life, PS1 output short, fuse); resistance to heat and fire (glow-wire on the enclosure and the parts carrying live parts); screws and connections; terminals (J1 wire range).
- **Inputs required:** critical-components list with certificates:
  - PS1 IRM-10-5 (CB/UL);
  - K1–K4 G5NB-1A4-EL-HA (UL E41515, VDE 137575);
  - F1/F2, RV1, J1;
  - PCB laminate (CTI, V-0);
  - **production enclosure material (not printed)**;
  - plus the insulation map (`R7D_insulation_map.png`) and assessment.

### 3.2 EMC
- Emission: CISPR 32 or CISPR 14-1 by route (+ discontinuous disturbance from relay switching if CISPR 14-1).
- Immunity:

| Test | Standard | Level / condition |
|---|---|---|
| ESD | IEC 61000-4-2 | plan in RD-154 |
| Radiated immunity | IEC 61000-4-3 | — |
| EFT | IEC 61000-4-4 | AC port and relay outputs |
| Surge | IEC 61000-4-5 | 1 kV L–N / 2 kV L–PE |
| Conducted immunity | IEC 61000-4-6 | — |
| Voltage dips | IEC 61000-4-11 | — |

- Radio EMC: ETSI EN 301 489-1/-17.

### 3.3 ESD (product level)
- Per `RD-154-optionC-EVT-acceptance.md`: contact ±4 kV (level 2) and air ±8 kV.
- Points: USB shell, SMA (only if the SMA variant is used), nose face at the FPC area, HMI window, enclosure seams.
- Pass criterion B, with no relay state change.

### 3.4 RF
- Conducted/radiated to **EN 300 328 v2.1.1+** (or FCC 15.247), on the finished product with the chosen antenna.
- RF exposure: EN 62311 / EN 62479.
- Antenna in-enclosure S11 and efficiency measurement (FPC variant) before the formal test.

## 4. Labs (candidates, Thailand)

| Lab | Basis | Scope to request |
|---|---|---|
| NBTC Testing (สำนักงาน กสทช.) | named on the NBTC SDoC page | RF to TS 1035 |
| PTEC (NSTDA Electrical and Electronic Products Testing Center) | named on the NBTC SDoC page | RF, EMC, safety |
| EEI (Electrical and Electronics Institute) | named on the NBTC SDoC page | RF, EMC, safety |
| Accredited international labs with Thai offices | not checked in this session | CB scheme IEC 60730-1, CE RED |

Accreditation scopes and quotations: **TO REQUEST**. No files have been sent to any lab; external upload remains NO-GO.

## 5. Documents to prepare

| # | Document |
|---|---|
| 1 | Company registration (DBD) certificate, ≤ 90 days old at filing; DGA Digital ID; power of attorney (if used) |
| 2 | Product description, model name, photos, label artwork (NBTC label rules page) |
| 3 | Technical specification showing frequency and output power (ESP32 TX power table, antenna gain) |
| 4 | Schematics, BOM with critical components and certificates, PCB insulation map, enclosure material data |
| 5 | User / installation manual (DIN mounting in a TIS 1436-3 board, wiring, strip length, isolation before service, MAINS warnings) |
| 6 | Full test reports: RF, electrical safety, EMF/SAR (as applicable), EMC |
| 7 | Risk assessment and the insulation assessment signed by an independent assessor |

## Sources (official)
- NBTC SDoC online: https://standard.nbtc.go.th/บริการออนไลน์/SDoC-Online.aspx
- NBTC technical standards list: http://standard.nbtc.go.th/index.php/standard/
- TISI TIS 1436 Part 3-2564 licence record: https://a.tisi.go.th/t/?n=1436+%E0%B9%80%E0%B8%A5%E0%B9%88%E0%B8%A1+3-2564
- TISI TIS 60669 Part 2(1)-2567 record: https://a.tisi.go.th/t/?n=7994
