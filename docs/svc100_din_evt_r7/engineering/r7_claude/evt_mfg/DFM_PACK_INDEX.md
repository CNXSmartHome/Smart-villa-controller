# DFM pack for the factory — R7I EVT (staging only, NOT SENT)

Staging folder (local, not committed): `_review_export/R7I_DFM_pack/`. SHA-256 manifest: `R7I_DFM_pack_SHA256SUMS.txt`.

| File in the pack | Source |
|---|---|
| `main/gerber/*`, `hmi/gerber/*` (Gerber X2 + drill + map + job) | R7I_mfg_pkg (unchanged) |
| `main/main_bom_wifi.csv`, `main/main_cpl_wifi.csv`, `main/main_assembly_drawing.pdf` | R7I_mfg_pkg |
| `hmi/hmi_bom.csv`, `hmi/hmi_cpl_assembly.csv`, `hmi/hmi_assembly_drawing.pdf` | R7I_mfg_pkg |
| `FAB_AND_ASSEMBLY_NOTES_EVT.md` | evt_mfg |
| `STENCIL_CLOSURE_EVT.csv` | evt_mfg (from `R7I_stencil_dnp.txt`) |
| `DFM_QUESTIONS.md` (section A only — **without** the assessor questions) | r7i/DFM_AND_ASSESSOR_QUESTIONS.md |
| `CONSIGNED_PARTS_EVT.csv` (PS1 loose, K1–K4, F1/F2, RV1) | evt_mfg/PROCUREMENT_EVT5.csv |

Not in the pack: the LAN adapter, `main_bom_lan`/`cpl_lan`, `*_all` CPLs, internal documents, and the NEGATIVE file.
**Before sending:** run `shasum -c` again, the user approves (checklist item 1.9), then pick the factory.
