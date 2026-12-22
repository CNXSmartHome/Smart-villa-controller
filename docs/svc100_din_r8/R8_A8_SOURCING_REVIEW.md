# R8-A8 sourcing review v1 (PO Design-for-Sourcing, 2026-12-22)

Files:
- `R8_A8_SOURCING_BOM.csv` — 90 lines, 34 critical;
- `calc/sourcing_a8.py` and `calc/sourcing_a8_out.txt`.

Stock figures come from the JLC parts database on the PO Mac, 2026-12-22. They are a snapshot, not a reservation. MOQ, lead time and Thai-channel entries are **[ESTIMATE]** unless a source is named. This is a desk review only: no quote was requested and nothing was ordered.

## Readiness by quantity (JLC assembly stock, critical parts)
| Quantity | Blocking items |
|---|---|
| 5 units | **DMPH6050SSDQ-13 (3 per unit)**: not in the JLC assembly database (LCSC lists C5273044; DigiKey has stock, 12-week manufacturer lead time). For EVT, consign it or choose a reviewed substitute. Everything else is in stock. |
| 100 | the above, plus KEFA 5.08 headers (stock 54–97), B2B socket (17), TPS7B8633-Q1 (30) |
| 500 | the above, plus THVD2410 (1,088 < 1,500 for SVC-200), KEFA 3.81 (956 < 2,000) |
| 1,000 | the above, plus B2B header (983 < 1,000) |

Logic, supervisors, TCA9555, TPS4H160, TPS26600, ESP32-S3 module, buck, RTC, MOSFETs AO3400A/AO3401A and the bulk capacitor are in stock above 1,000-unit needs.

## Second-source status (PO rule 4)
- **Drop-in on the same footprint:**
  - all 74LVC logic (TI ↔ Nexperia);
  - TCA9555 ↔ PCA9555;
  - THVD2410 ↔ THVD2450 (EMC review for the faster edge);
  - TPS3700 ↔ TLV6700;
  - AO3400A/AO3401A (several makers);
  - TLV431 (MCC);
  - B2B header (Amphenol) and generic socket;
  - inductor and bulk capacitor equivalents.
- **Same part from a second distributor only** (single manufacturer):
  - TPS4H160B-Q1, ESP32-S3-WROOM-1, PCF85063A, USB4105.
  - The Thai channel is **DigiKey Thailand** (digikey.co.th, priced in THB): it lists ESP32-S3-WROOM-1-N8 and shows TPS4H160BQPWPRQ1 in stock.
- **Needs review before it counts:**
  - TPS7B8633-Q1 → Infineon TLS850D0TAV33 (pinout [VERIFY]);
  - TPS26600 → TPS26602 (different MODE behaviour);
  - KEFA → DEGSON / Phoenix T6 (dimensions [VERIFY]);
  - TLV803S.
- **Open — no second source found yet:**
  - DMPH6050SSDQ-13 (60 V dual P-channel, SO-8);
  - LMR51610 (SOT-23-6, 60 V, 1 A buck).

## Rule checks
- Rule 3 (no hard-to-get model-specific mechanics): the enclosure moves from Phoenix BC to our own 3D print; standoffs and screws are standard M3. ✓ in design, not yet built.
- Rule 6: every substitute above marked REVIEW needs an electrical (and for KEFA a mechanical) check before it is entered as an approved alternate.
- Rule 9: no substitute that lowers voltage, current, temperature or safety ratings is proposed. TPS26602 and TLS850 are flagged for review for exactly this reason.

## Actions
1. DMPH6050SSDQ-13:
   - for the 5 EVT units, consign it to JLC from DigiKey, or hand-place it;
   - in parallel, find a 60 V dual P-channel SO-8 in the JLC database with ≥ the same SOA, Rds(on), Vgs rating and AEC grade, then review it.
2. KEFA 5.08, B2B socket and TPS7B86: ask LCSC/JLC for factory lead time and price at 100/500/1,000. A JLC BOM upload needs PO approval.
3. Thai local shops for passives and the 3D-print filament: PO to name preferred shops; I can then check their listings.
