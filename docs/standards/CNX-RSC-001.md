# CNX-RSC-001 — Regional Sourcing & Component Selection Standard

| | |
|---|---|
| Owner | CNX Smart Solutions Co., Ltd. — Hardware |
| Applies to | SVC-100, SVC-200, CNX RoomBus devices, and all future CNX hardware |
| Revision | 1.1 = 1.0 + amendments A1–A8 (disposition on d72a7be) + reviewer amendments on 2217b3e (A1/A2 changed, R1–R4 added) + A9-1…A9-4. Reviewer: ACCEPT WITH CHANGES, recommended for PO approval; **pending PO approval** — 2026-12-22 |
| Origin | RD-A8-BOM-REVIEW and the PO Design-for-Sourcing decision (2026-12-22) |

## 1. Principle

CNX buys from Thailand, China and Asia first. Regional sourcing must **never** lower safety, ratings, durability or serviceability.

Cost is optimised only after every requirement in §3 is met. If a regional part cannot meet a requirement, a non-regional part is used and the reason is recorded.

## 2. Supplier tiers (search in this order, record every result)

| Tier | Sources | Use |
|---|---|---|
| T1 | LCSC / JLCPCB parts library (incl. JLC Basic), Thai distributors (e.g. DigiKey TH, RS TH, Element14 TH, local stockists) | Default |
| T2 | Asian franchised makers via their distributors (Samsung EM, Yageo, Uni-Royal, FH, Sunlord, Walsin, Kangnex, Degson, XKB, Hong Cheng, HXY/UMW…) | Second source |
| T3 | Global franchised (Mouser, DigiKey global, Arrow, Farnell) | Only when T1/T2 cannot meet §3, or for safety-critical ICs with a single qualified maker |

## 3. Non-negotiable requirements (a part that misses one is **Rejected**)

1. **Electrical match on every stated attribute:**
   - resistance or capacitance;
   - tolerance (the catalog value must be ≤ the requirement);
   - voltage (≥ the requirement);
   - dielectric (an exact match when the schematic states one; X7R, X7S or C0G when it is unstated);
   - power (≥ the requirement);
   - package (must equal the footprint).

   Unstated MLCC voltage means ≥ 2× the netlist rail. An unknown rail means 50 V. This rule is enforced by `gen/passive_match.py` and `gen/test_bom_integrity.py`.
2. **No prefix or "close enough" matching.** A family stem (e.g. `74LVC1G08`) is accepted only when the MPN's package code matches the footprint.
3. **Safety-critical parts** may not be substituted for cost without a focused engineering review. These are: TPS4H160B, TPS26600, THVD2410, TPS3700, TPS3808, hardware keep-alive, fault latch, OVP, fuses, TVS, series protection, and mains-adjacent parts.
4. **Ratings, thermal margin, fault protection, creepage and clearance** are never reduced. DRC and ERC rules are never relaxed to make a BOM or a layout pass.
5. **Field-wired parts** (terminals, DIP switches on bus lines, protection) must be rated for the miswire cases the product claims (V-7: 24 V and 48 V passive PoE, and reverse polarity), not only for nominal levels. The analysis must include **faults below the trip threshold** of any series protection, every switch state, contact voltage and current, and TVS energy coordination. A switch rated below the fault voltage does not "cover" that fault (A5).
6. **Lifetime:** bulk electrolytic and polymer capacitors ≥ 105 °C. Target 5000 h, or a recorded derating calculation. Operating range −20…+70 °C ambient minimum for DIN-rail products **[PO to confirm]**.
7. **Identity (A1):** the MPN, manufacturer and LCSC code must be the same part. This is proven from **two independent sources**:
   - the distributor listing record (`gen/lcsc_identity.csv`, with date);
   - the MPN code decode (`gen/mpn_decode.py`).
   The selection catalog is checked against both and is never its own evidence.
   **Reviewer amendment (2217b3e):** the manufacturer's and the distributor's records are the identity evidence; the MPN decode is a supplementary check only.
   **A9-1:** the native KiCad netlist is the source of truth for Value, Footprint, Manufacturer, MPN, LCSC and the variant/DNP state of every BOM line (main and variant BOMs). Active parts (D, Q, U, L, Y) are checked for function and package against `gen/active_identity.csv` (maker ordering tables). Safety-critical parts carry a frozen required-fit list; a DNP or a lost variant fails.
8. **Regression (A2):** every BOM revision must pass `test_bom_integrity.py` (main BOM and every variant BOM, refs against the KiCad netlist, FIT/DNP parity, unresolved-ref allowlist with exact counts). `test_bom_mutations.py` must show every mutation class caught. A test that misses a known mutation is a defect in the test.
   **A9-2:** at least 28 mutations, including edits made consistently in the netlist and every BOM (function swap, package change, safety DNP, variant change). The unresolved-ref allowlist may only change when the cause is fixed, never to make the test pass.

## 4. Second source

| Class | Rule |
|---|---|
| Passives | At least 2 qualified makers per value/package/rating. Prefer JLC Basic for the primary |
| Logic / supervisors | Pin- and package-compatible second maker (TI ↔ Nexperia ↔ Diodes ↔ UMW/HXY) is acceptable after a datasheet threshold/timing comparison. Logic that is part of the fault latch, keep-alive or OVP: same function, same thresholds, focused review |
| Power / protection ICs | A second source exists only if it is pin- and footprint-compatible and passes a focused review. Otherwise record "single source" with a stock buffer (§6) |
| Connectors | A second maker with the same pitch, pinout and mating plug, checked against the maker's drawing (mechanical mating). B2B: no reduction of ground contacts, guarding or CPU_PRESENT protection |
| Mechanical | Standard parts only: ISO metric screws, M3 standoffs, M3 heat-set inserts, DIN 35 mm clips. Nothing model-specific |

## 5. Footprint policy
Footprints are standard IPC sizes, so substitutes fit. The layout should allow a second source wherever the footprint can stay identical (e.g. 0603 / 0805 / SOT-23-5 / TSSOP). Footprints are never changed for cost.

## 6. Readiness levels (stock check date must be recorded)

| Level | Quantity | Requirement |
|---|---|---|
| R5 | 5 (EVT) | Every part in stock at one T1/T2 source ≥ 2× the quantity |
| R100 | 100 | Stock ≥ 3× the quantity at the primary, or primary + approved alternate |
| R500 | 500 | Primary + approved alternate in stock, or manufacturer lead time ≤ 12 weeks recorded |
| R1000 | 1000 | As R500, plus a quotation from the CM or distributor |

## 6b. Stock requirement per FIT quantity (A9-3)
The quantity in §6 is a number of **units**. The stock needed for a part line is:

`need = (FIT quantity per unit, worst of the variants being built) × units × factor + spares`

with factor ×2 for R5 (EVT), ×3 for R100 and ×1 for R500, and spares = max(2, 3 %) of parts per line (R1) (plus an alternate or a recorded lead time ≤ 12 weeks). Stock is a dated listing snapshot, not a reservation; unknown stock is OPEN. The check is `docs/svc100_din_r8/calc/stock_req_a9.py`.

## 6a. Stock type (A3)
Every AVL line records its stock type:

- JLC Basic;
- JLC Extended;
- LCSC only, not in the JLC assembly DB (consign or global sourcing);
- global authorised distributor.

A part that is not in the assembly DB is a sourcing action, not a silent assumption.

## 7. Evidence classes (every BOM / AVL line)

- **Verified:** the attributes were read from the maker's datasheet or the distributor listing. The date and URL are recorded. The identity check passed.
- **Candidate:** a plausible part with partial evidence, such as an unverified code, stock risk or a missing datasheet check.
- **Rejected:** fails §3.
- **Not Verified:** no evidence read yet.
- **OPEN (A4):** any field without evidence (MOQ, lead time, quote, quote date, stock) is written as OPEN, never left blank or guessed. A quote exists only as a dated document from the supplier.

"Verified" means the documents match the requirement. **It does not mean the part was tested.** Bench qualification is a separate gate. AI or CAD checks are not an independent safety approval.

## 8. Enclosure
The CNX DIN enclosure is CNX's own design, 3D-printed in Thailand:

- EVT: FDM in PETG or ASA.
- Volume: Thai SLS/MJF, or an injection-mould decision at ≥ 1000 units.

Material must be V-0 or have a recorded flammability justification **[PO/Reviewer]**. Only standard M3 inserts and screws are used.

## 8a. Cost and quotations (A6, A7)
- Design-to-cost targets refer to **500 units** and are not a production commitment.
- Estimate tables and quote tables are kept separate for 5/100/500/1000 units.
- Quote-only BOM exports carry only Comment / Designator / Footprint / LCSC / Qty, and list unresolved references as OPEN rows.
- Nothing is uploaded to a manufacturer or distributor without explicit PO authorisation.

## 8b. EVT parts (A8)
EVT keeps the parts that the reviewed design was analysed with, for example DMPH6050SSDQ-13 and KEFA/B2B 2x36, and obtains them by exact-MPN quote or consignment.

Alternates are qualified in parallel. A substitute for a safety-related part enters the design only through a focused ECO review.

**A9-4:** for EVT the safety-critical ICs stay as reviewed (TPS4H160B, TPS26600, THVD2410, TPS3700, TPS3808, TPS7B86, LMR51610, keep-alive and fault-latch logic, DMPH6050SSDQ-13). A part short at R100/R500 is solved by exact-MPN sourcing from another authorised source first; a different MPN is an ECO. No RFQ is sent and no BOM is uploaded without PO authorisation.

## 8c. Reviewer amendments R1–R4 (review of 2217b3e)
- **R1 Stock:** stock need = parts per unit × units **plus spares/attrition**, never the number of units alone (§6b).
- **R2 Status ladder:** *Verified* (documents match), *Qualified* (passed engineering/bench qualification) and *Approved for Production* are separate states; one never implies the next.
- **R3 Footprints:** a standard footprint does not prove that parts from different makers are interchangeable; each alternate needs its own datasheet/drawing check.
- **R4 3D-printed enclosure:** material, wall thickness, print process and properties of the finished part are evaluated; flame or heat performance is never claimed from the material name (PETG, ASA) alone.

## 9. Change control
A change to this standard needs Independent Reviewer review and PO approval. Each project BOM run must pass `test_bom_integrity.py` (or an equivalent) before review.
