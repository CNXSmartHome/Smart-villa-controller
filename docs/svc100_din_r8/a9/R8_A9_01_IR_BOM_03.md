# RD-A9-01 — IR-BOM-03: native netlist as source of truth

Baseline 2217b3e. Scope: BOM data consistency only. A pass is **not** a component qualification or a safety approval.

## What changed in `gen/test_bom_integrity.py` (rev 3)

| Check | Source of truth | Applies to |
|---|---|---|
| Value, Footprint, Manufacturer, MPN, LCSC equal the netlist field | KiCad 10 netlists `reports/a8/a8_svc_{pwr,cpu}_net.xml` | main BOM + SVC-100 + SVC-200, every line |
| Fit state per variant | netlist `dnp` property → DNP/DNP; `Variant` "SVC-200 only" → DNP/FIT; "SVC-100 only" → FIT/DNP; none → FIT/FIT; any other Variant text fails | main BOM columns and each variant BOM `Fit` |
| Active part function | value's first token must start with the function stem of the MPN's record in `gen/active_identity.csv` | every D/Q/U/L/Y ref with an assigned MPN |
| Active part package | MPN package designator (record `FootprintMatch`) must appear in the footprint | same |
| Safety-critical fit | `SAFETY_REQUIRED` (76 refs: 58 both variants, 18 SVC-200), frozen from A8; must be FIT in netlist and main BOM where required; a part flagged safety-critical in `active_identity.csv` but absent from the list fails | both boards |

`gen/active_identity.csv` (41 records) holds MPN → function, package designator and safety flag. It is written from the makers' part-number schemes / ordering tables, independent of `passive_match.CAT` and of the BOM. These records were not re-fetched from the datasheets this round; that is noted in the Source column and stays an OPEN evidence item for EVT incoming inspection.

The allowlist `OPEN_REFS` and `EXPECT_OPEN` (SVC-100 = 11, SVC-200 = 17) are **unchanged**.

## Mutation tests (`gen/test_bom_mutations.py`)

The harness now also copies both netlists and can edit them (value, footprint, fields, `dnp`), so a change made consistently in the netlist and all BOMs is tested too.

| # | Case | Source | Caught by |
|---|---|---|---|
| 25 | C10 10 µF → 2.2 µF C28234, with MPN, LCSC and Value changed in all three BOMs | Independent Reviewer (2217b3e review) | netlist field truth + listing check |
| 26 | Rail safety switch Q5 set DNP on both variants in all three BOMs | Independent Reviewer | netlist variant truth + SAFETY_REQUIRED |
| 27 | LCSC code of C10 deleted in all three BOMs | Independent Reviewer | netlist field truth |
| 28 | ESP32 U1 MPN/LCSC replaced by TPS26600PWPR / C544399 in all three BOMs | Independent Reviewer | netlist field truth + active function |
| 29 | Manufacturer changed in all three BOMs | Claude | netlist field truth |
| 30 | SVC-200-only D7 marked FIT on SVC-100 | Claude | netlist variant truth |
| 31 | U9 AND → OR (same package) in netlist and all BOMs | Claude | active function |
| 32 | TVS D28 `dnp` in netlist and DNP in all BOMs | Claude | safety-critical DNP |
| 33 | U2 footprint → SOT-223 in netlist and all BOMs | Claude | active package |
| 34 | U41 TPS4H160 made SVC-200-only in netlist and BOMs | Claude | safety-critical variant |

Result: **34/34 caught**, baseline 0 failures (`a9_01_mutations.out`). Integrity: 0 failures, 8 OPEN notes (not decodable: VZH221M1HTR-1010, RCA03430KFLF) (`a9_01_integrity.out`). `OPEN_REFS` / `EXPECT_OPEN` unchanged.

## Limits
- The netlist is the truth for *what the schematic says*; it cannot detect a wrong value chosen in the schematic itself. That remains a design-review item.
- A consistent edit of the netlist, the BOMs **and** `SAFETY_REQUIRED` / `active_identity.csv` together is not detectable by a self-test; those two files are review-controlled.
- Per CNX-RSC-001 A1 (as amended by the reviewer), maker and distributor records are the identity evidence; the MPN decode is a supplementary check.
