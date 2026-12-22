# RD-A12-01 — BOM closure and AVL change control

- IR-BOM-03/04: **Closed (data-integrity scope only)**, per the reviewer at 5d8ce63. Unresolved FIT refs (SVC-100: 11, SVC-200: 17) and the LUTE PTCs F5/F8/F9 stay OPEN.
- IR-AVL-01 is accepted as the safety-component change control.
- Test rev 6 adds three groups of checks.
  - **Duplicate approval records** and **invalid status**. Status must start with Approved for EVT design, Approved candidate, or OPEN.
  - **Unauthorized AVL change.**
    - Every AVL row is compared with `approved_safety_parts_baseline.csv`, the copy the reviewer accepted at 5d8ce63, locked by SHA-256 in the test.
    - A row that differs, a new row or a removed row fails unless its `ECO` field cites an ECO in `eco_register.csv` with Status = Approved.
  - **ECO register lock**: the set of Approved ECOs is pinned by SHA-256. Self-approving an ECO fails until a reviewed edit of the constant.
- Mutations: 48/48 caught (8 new A12 cases, including consistent AVL + netlist + BOM changes without an ECO or with a Proposed ECO, tampering with the baseline, and self-approval in the register). The baseline gives 0 failures.
- A passing integrity test does **not** mean the BOM is approved for production.
