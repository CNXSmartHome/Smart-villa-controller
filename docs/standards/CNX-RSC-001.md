# CNX-RSC-001 — Regional Sourcing & Component Selection Standard

| | |
|---|---|
| Owner | CNX Smart Solutions Co., Ltd. — Hardware |
| Applies to | SVC-100, SVC-200, CNX RoomBus devices, and all future CNX hardware |
| Revision | 1.0 (draft for Independent Reviewer and PO approval) — 2026-12-22 |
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
5. **Field-wired parts** (terminals, DIP switches on bus lines, protection) must be rated for the miswire cases the product claims (V-7: 24 V and 48 V passive PoE), not only for nominal levels.
6. **Lifetime:** bulk electrolytic and polymer capacitors ≥ 105 °C. Target 5000 h, or a recorded derating calculation. Operating range −20…+70 °C ambient minimum for DIN-rail products **[PO to confirm]**.
7. **Identity:** the MPN, manufacturer and LCSC code must be the same part. The MPN code is decoded against the listed attributes (the test does this for Samsung CL, Uni-Royal, Yageo CC/RC and FH).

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

## 7. Evidence classes (every BOM / AVL line)

- **Verified:** the attributes were read from the maker's datasheet or the distributor listing. The date and URL are recorded. The identity check passed.
- **Candidate:** a plausible part with partial evidence, such as an unverified code, stock risk or a missing datasheet check.
- **Rejected:** fails §3.
- **Not Verified:** no evidence read yet.

"Verified" means the documents match the requirement. **It does not mean the part was tested.** Bench qualification is a separate gate. AI or CAD checks are not an independent safety approval.

## 8. Enclosure
The CNX DIN enclosure is CNX's own design, 3D-printed in Thailand:

- EVT: FDM in PETG or ASA.
- Volume: Thai SLS/MJF, or an injection-mould decision at ≥ 1000 units.

Material must be V-0 or have a recorded flammability justification **[PO/Reviewer]**. Only standard M3 inserts and screws are used.

## 9. Change control
A change to this standard needs Independent Reviewer review and PO approval. Each project BOM run must pass `test_bom_integrity.py` (or an equivalent) before review.
