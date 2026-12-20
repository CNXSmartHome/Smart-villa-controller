# SUPERSEDED — DO NOT USE (EVT-R7H RD-190, 2026-12-20)

The following R7F files are **superseded and must not be used for purchasing, kitting or assembly**:
- `R7F_RD179_main_bom.csv` — grouped BOM whose 100 nF line is wrongly marked DNP (C4 bootstrap, C7, C10–C12, C15, C17, C21, C23, C24, C30–C35, C63 are FITTED). Detected by `tools/bom_integrity.py` as "MIXED GROUP".
- `R7F_RD179_main_cpl.csv`, `R7F_RD179_adapter_bom.csv`, `R7F_RD179_adapter_cpl.csv` — superseded with the R7F package.
- `_review_export/R7F_fab_local/` (local package) — superseded in full.
- RD-179 §2 DNP list (21 parts) — wrong; real DNP = BT1, U5, C25, D39.

Also superseded for BOM purposes: `../../r7e/evidence/R7E_BOM_*.csv` (proposal-era variant BOMs).

Valid BOM source: the current schematic + `tools/bom_integrity.py` PASS, exported in the latest R7H package (RD-194).
