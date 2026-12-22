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

The harness now also copies both netlists and can edit them (value, footprint, fields, `dnp`), so a change made consistently in netlist and all BOMs is tested too.

| # | New case | Caught by |
|---|---|---|
| 25 | Manufacturer changed in all three BOMs, netlist unchanged | netlist field truth |
| 26 | SVC-200-only D7 marked FIT on SVC-100 (main + SVC-100 BOM agree with each other) | netlist variant truth |
| 27 | U9 74LVC1G08 → SN74LVC1G32DBVR (OR, same SOT-23-5) in netlist and all BOMs | active function |
| 28 | TVS D28 set `dnp` in netlist and DNP in all BOMs | safety-critical DNP |
| 29 | U2 TPS7B86 footprint → SOT-223 in netlist and all BOMs | active package |
| 30 | U41 TPS4H160 made SVC-200-only in netlist and BOMs | safety-critical variant |

Result: **30/30 caught**, baseline 0 failures (`a9_01_mutations.out`). Integrity: 0 failures, 8 OPEN notes (not decodable: VZH221M1HTR-1010, RCA03430KFLF) (`a9_01_integrity.out`).

**Note:** the Independent Reviewer report that defines the "4 cases" was not in this repo or in the message. Cases 25–28 are taken from the RD-A9-01 wording (netlist field truth, variant/DNP, active function/package, safety DNP); 29–30 are extra. If the reviewer's 4 cases differ, they will be added as given.

## Limits
- The netlist is the truth for *what the schematic says*; it cannot detect a wrong value chosen in the schematic itself. That remains a design-review item.
- A consistent edit of the netlist, the BOMs **and** `SAFETY_REQUIRED` / `active_identity.csv` together is not detectable by a self-test; those two files are review-controlled.
