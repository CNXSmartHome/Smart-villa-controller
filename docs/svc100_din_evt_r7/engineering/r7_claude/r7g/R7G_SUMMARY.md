# EVT-R7G — summary (branch hardware/svc100-din-evt-r7g-claude, from 4ced635)

**Roles:** Codex owns firmware. Claude owns hardware, mechanical, DFM, DFT, BOM and safety preparation.

| RD | Result | Class | Commit |
|---|---|---|---|
| 180 RV1 | 1.1 mm drill imported. Only the two RV1 drills changed; SELV ≥ 8.845 mm; ring 0.35 mm nominal / 0.235 mm worst; DRC 0 errors | CAD | 36b52b0 |
| 181 Component audit | MPN/footprint/polarity verified against the netlist; lifecycle of critical parts checked. **R7F DNP list corrected** (real DNP = BT1, U5, C25, D39) | CAD + public data | bd86c03 |
| 183 HW–FW interface | `docs/SVC100-HARDWARE-INTERFACE.md` handed to Codex, with firmware findings F1–F15 and hardware items H1–H3 (nothing changed) | spec | 64257a4 |
| 184 Mechanical | T2/T3 CAD re-run, USB-C window +0.25 mm per side, no interference, STEP/STL and assembly instructions. **Physical dry fit not done** | CAD | bfe55e5 |
| 185 DFM/DFA/DFT | offline Gerber/drill/BOM/CPL consistent on 3 boards; no fiducials (use panel rails); HMI J7/J8 notes; 30 bottom test points | CAD | bfe55e5 |
| 187 Test jig | SELV bed-of-nails concept (CAD + drill table) and 15-step test plan; MAINS tests left to a lab | design | bfe55e5 |
| 182/189 Safety | gate register G1–G14, certificate status, assessor issues A1–A14, EVT/EMC/ESD/RF/safety test plans | preparation | 400bb17 |
| 186 Cost | USD/unit Wi-Fi 140.7 / 77.2 / 65.7 / 60.3; LAN 168.4 / 99.2 / 86.2 / 79.7 (at 10 / 100 / 500 / 1,000); budgetary | estimate | this commit |
| 188 Package | `_review_export/R7G_mfg_pkg/` + `R7G_mfg_pkg.zip`, SHA-256 manifest, **ENGINEERING REVIEW — NOT FOR FABRICATION**, local only | files | this commit |

**Gates:**
- fabrication: NO-GO;
- 230 VAC: NO-GO;
- safety gates: OPEN;
- no production tag;
- canonical, SVC-200 and RoomBus: untouched.
