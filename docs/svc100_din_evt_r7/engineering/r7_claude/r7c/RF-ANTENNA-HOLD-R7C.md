# EVT-R7C C4: antenna, HOLD on GW.15.2113 and alternatives

**Decision applied:** Taoglas GW.15.2113 is **ON HOLD** until Taoglas confirms in writing which gain figure is correct. Its documents disagree:
- datasheet SPE-13-8-034-H: 2 dBi peak;
- product web page: "Gain (Max) 4.64";
- one distributor listing: 6 dBi.

The inquiry text is in `TAOGLAS-INQUIRY-R7C.txt`. It has **not been sent**. Taoglas takes inquiries through web forms (engineering support / customer service); submitting one is an external action that needs the owner's approval.

## Certification condition (module), checked 2026-12-20

| Source | Antenna |
|---|---|
| Espressif ESP32-WROOM-32E/32UE datasheet **v2.1 (2026-08-05)**, §10.2 | Certification antenna is the **first-generation monopole, material code TFPD05H08750011**. Recommended maximum gain **≤ 2.33 dBi** (the certification antenna's gain), 50 Ω. A different type or gain may need additional testing (e.g. EMC). The module ships without an antenna. |
| FCC user manual 2AC7Z-ESPWROOM32UE (v0.1, 2019) | "Dipole antenna with IPEX connector, peak gain 2.33 dBi" |
| Antenna spec TFPD05H08750011 (filed by Espressif under FCC ID 2AC7Z-ESPS2SOLO2U, issue 2017-10-23) | 2400–2500 MHz, 50 Ω, VSWR < 2.5, gain > 1.0 dBi, vertical polarisation, length 100 mm, **IPEX gen-1 connector** (integral cable, no SMA) |

**Conflict:** the current datasheet says *monopole*, while the 2019 FCC manual says *dipole*. Both give 2.33 dBi. Which antenna type the grant actually covers must be confirmed from the grant's test report or by Espressif. **OPEN.**

## Candidates

| Candidate | Type / gain | Connector | Fit with SVC-100 | Status |
|---|---|---|---|---|
| Taoglas GW.15.2113 | dipole, 2 dBi (datasheet) vs 4.64 (web) | SMA(M), hinged | fits the R7C SMA jack | **HOLD** |
| Taoglas GW.11.A113 | dipole, **2.3 dBi peak**, −0.88 dBi average, 80 % efficiency, 2400–2483.5 MHz, 50 Ω, 1 W (datasheet SPE-18-8-019/A) | SMA(M), hinged, TPE | fits the R7C SMA jack; 2.3 ≤ 2.33 dBi with 0.03 dB margin | **Preferred alternative**, pending a written gain confirmation like the one asked for GW.15 |
| Espressif certification antenna TFPD05H08750011 | monopole per datasheet, 100 mm, gain > 1.0 dBi (spec), ≤ 2.33 dBi (cert) | **IPEX gen-1 on an integral cable**; no SMA | Matches the grant exactly. It would replace SMA + coax with a cable through the R7C insulated feedthrough (grommet in place of the jack) and **removes all accessible SELV metal at the antenna**. The radiator must sit outside the consumer unit, and the cable length must allow that. Availability from Espressif or its supplier is unknown. | **Evaluate**: request a sample and the supply route from Espressif |

**Recommendation for EVT:**
1. **GW.11.A113** on the R7C SMA jack, provided Taoglas confirms the peak gain in writing.
2. In parallel, ask Espressif for TFPD05H08750011 samples and for the grant's antenna type. That antenna is the lowest-risk route for module-grant reuse and for insulation, because it has no accessible metal.

## Unchanged rules
- 50 Ω, peak gain ≤ 2.33 dBi, the same type as the grant.
- RF output power not above the module's certified table.
- Cable loss is not used to justify a higher gain.
- In a metal consumer unit, the radiator must be outside the metal.
