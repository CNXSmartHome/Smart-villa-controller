# EVT-R7 closure item 7: external antenna selection and Thai NBTC review

**Module:** U2 ESP32-WROOM-32UE-N4 (U.FL / IPEX connector).

**Desk review only.** Nothing here is evidence of compliance.

## 1. Module certification antenna conditions (sources checked 2026-12-20)

| Source | Antenna condition |
|---|---|
| Espressif FCC user manual, FCC ID 2AC7Z-ESPWROOM32UE | Dipole antenna with IPEX connector, peak gain 2.33 dBi |
| Espressif ESP32-WROOM-32E/32UE datasheet v2.1 | Maximum gain of the external antenna must not exceed 2.33 dBi, which is the gain of the antenna used for certification |
| Espressif forum (staff reply) | Recommends external antenna gain ≤ 2.33 dBi. A user reading the TÜV test report says FCC 15C testing used an external PIFA at 4.0 dBi. **This conflicts with the manual and is unverified.** |
| Other FCC grantees re-using the module (e.g. 2BFD7-ESPWROOM32UE) | Their own antenna list (dipole 2.37 dBi / monopole 3.95 dBi). **This applies to that grantee only, not to Espressif's grant.** |

**Design rule adopted for SVC-100:**
- antenna type is **dipole**;
- **peak gain ≤ 2.33 dBi** in the 2400–2483.5 MHz band, as stated on the antenna manufacturer's datasheet;
- 50 Ω, linear polarisation.

The CE/RED and other regional conditions of the module (TELEC, KC and so on) must be read from Espressif's certificate PDFs before the BOM is frozen. **OPEN.**

## 2. Antenna selected (EVT, pending confirmation)

**Taoglas GW.15.2113:** 2.4 GHz hinged dipole, SMA(M), peak gain **2 dBi**, VSWR ≤ 1.8, 50 Ω, −40…+85 °C. Values are from Taoglas datasheet SPE-13-8-034-H.

- Type matches (dipole) and peak gain (2 dBi) is below the 2.33 dBi limit.
- **Discrepancy to resolve before BOM freeze:**
  - Taoglas' product web page lists "Gain (Max) 4.64" for the same part.
  - One distributor lists 6 dBi.
- **Action:** obtain the current datasheet revision and written confirmation of peak gain from Taoglas. If the confirmed peak gain is above 2.33 dBi, choose another dipole ≤ 2.33 dBi, for example Taoglas GW.11.A113 (2.3 dBi, SMA(M), datasheet SPE-18-8-019).
- The SMA gender must match the enclosure bulkhead. The EVT-R7 model uses an SMA bulkhead jack (female), so the antenna is SMA plug (male), **not RP-SMA**.

**Cable:** U.FL (IPEX MHF1) to SMA bulkhead jack, 1.13 mm or 1.37 mm micro-coax (the EVT-R7 model uses 1.37 mm), length ≤ 150 mm.
- Cable loss (~0.3–0.5 dB at 2.45 GHz) only lowers EIRP. It must **not** be used to justify a higher-gain antenna unless that is covered in a new test report.
- The cable route must also resolve the PS1/relay proximity finding in `MECH-R7-REPORT.md`.

**Installation note:** SVC-100 sits in a consumer unit, which is often metal. The antenna must be mounted outside the metal enclosure, or on a non-metallic cover window. An antenna inside a metal enclosure changes the radiated performance and is not represented by the module test.

## 3. Thai NBTC review for the finished product

| Topic | Finding |
|---|---|
| Standard | **NBTC TS 1035-2562** covers radiocommunication equipment in the 2.4 GHz and/or 5 GHz bands; WLAN 2.4 GHz falls under it |
| Conformity route | **SDoC** (Supplier's Declaration of Conformity), not Class A or Class B |
| Limits | 2400–2500 MHz, 100 mW EIRP |
| Accepted RF evidence | EN 300 328 v2.1.1 or later, or FCC 15.247 test reports (per compliance-consultant summaries; confirm against the NBTC TS text) |
| Applicant | Must be a Thai juristic or natural person, so CNX Smart Solutions Co., Ltd. once registered |
| New for 2026 | NBTC now requires an **electrical safety test report** (e.g. IEC 62368-1) as part of the SDoC for 2.4/5 GHz devices. For SVC-100 this ties RF approval to the same safety evidence that is still NO-GO. |

The ESP32 module's FCC/CE certificates do **not** by themselves make SVC-100 compliant. The finished product needs its own SDoC.

The module test reports may be referenced only if:
- the antenna and its installation stay within the certified conditions;
- RF output power is not raised (firmware must not exceed the module's certified power table).

TISI (มอก.) or other mandatory safety and EMC requirements for a mains-connected DIN controller in Thailand are **outside this review** and need a separate check. **OPEN.**

**Status:** desk review complete; antenna gain confirmation, module CE conditions, NBTC TS 1035 text check, safety report and TISI scope are **OPEN**. No certification is claimed.

## Sources
- Espressif ESP32-WROOM-32E/32UE datasheet v2.1: https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf
- FCC ID 2AC7Z-ESPWROOM32UE user manual: https://fcc.report/FCC-ID/2AC7Z-ESPWROOM32UE/4715319.pdf
- Espressif forum, approved antennas list for ESP32-WROOM-32UE: https://www.esp32.com/viewtopic.php?t=34702
- Taoglas GW.15.2113 datasheet: https://static.chipdip.ru/lib/935/DOC044935051.pdf
- Taoglas GW.15 product page: https://taoglas.com/product/gw-15-2-4ghz-dipole-antenna-smam-hinged
- Taoglas GW.11.A113 datasheet: https://www.farnell.com/datasheets/3797208.pdf
- IEEE 802.18-25/0113, overview of NBTC standards: https://mentor.ieee.org/802.18/dcn/25/18-25-0113-00-0000-overview-of-nbtc-standards-and-conformity-assessment.pdf
- Spilma, Thailand NBTC guide: https://www.spilma.com/en/guides/thailand-nbtc-certification
- Vista Laboratories, NBTC safety report requirement: https://www.vista-compliance.com/news/newsposts/2026/newspost260526
