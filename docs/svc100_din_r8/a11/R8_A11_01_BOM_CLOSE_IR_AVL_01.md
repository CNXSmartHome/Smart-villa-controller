# RD-A11-01 — BOM integrity close-out + IR-AVL-01

Baseline 031c134. The reviewer closed IR-BOM-03/04 in the scope of **data integrity**. TI C7666 (SN74LVC1G08DBVR) and C7835 (SN74LVC1G14DBVR) are accepted as approved candidates.

## IR-AVL-01 — approved safety-part gate
Problem: a clone part that carries its **true** maker name, made consistent across the netlist, the BOMs and the identity records, is "correct data" but an **unapproved part**. On 031c134 it passed the test.

Fix: `gen/approved_safety_parts.csv` holds one record per safety-critical ref, 76 in total (the `SAFETY_REQUIRED` set): MPN + Manufacturer + LCSC + status + ECO column. `test_bom_integrity.py` rev 5 then requires:
- every safety ref has a record;
- every FIT line of a safety ref in the main BOM and in both variant BOMs equals the record in **MPN, Manufacturer and LCSC**. Any other value fails with "change needs an approved ECO".

There is no automatic maker substitution. A change goes through an ECO, which updates the record (its ECO column) and the BOM together, under review.

| Status | Count |
|---|---|
| Approved for EVT design (reviewed A8–A11) | 59 |
| Approved candidate — TI original (reviewer A10) | 10 |
| OPEN — V-7 series element TBD (F3/F4/F6/F7; TBU candidate) | 4 |
| OPEN — LUTE PTC F5/F8/F9 (MPN-equivalent; maker ratings and time-to-trip not confirmed) | 3 |

OPEN records are reported as OPEN notes, never as a pass.

## Results
- Integrity: 0 failures, 24 OPEN notes (`a11_01_integrity.out`).
- Mutations: **40/40** caught (`a11_01_mutations.out`), adding:
  - **reviewer case:** U9 → C19829660 with Manufacturer "TECH PUBLIC" in the netlist and all BOMs;
  - **extra case:** U41 TPS4H160B → TPS4H160A with true data.
- `OPEN_REFS` / `EXPECT_OPEN` unchanged.

The approved list is a review-controlled file. A coordinated edit of the list together with the BOM is by design only possible through an ECO commit, which the reviewer sees.
