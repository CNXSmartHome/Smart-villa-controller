# R8 A16 — response to Independent Review A15 (baseline 27a20dd): evidence index and status

Baseline (schematics, PCBs, R7I, canonical, firmware) unchanged. Prototype-5 = SVC-100 Standard, fully populated. Fabrication, energizing, fault injection, production tag/release, external upload: **NO-GO**.

| # | Item | Evidence | Status |
|---|---|---|---|
| P0 | IR-A15-01 TCA9555 map | `gen/a16_iox_map_check.py` → `A16_IOX_MAP_CHECK.md` (48 pins + symbol pin names vs TI SCPS200E); `R8_A16_01_CODEX_CORRECTIVE_IOX.md`; A15 docs + Bus Manager §13 corrected | **done**: U46 0x24, U47 **0x21**, MODEL_ID0/1 = U47 **P03/P04**, P07 PG_3V3, P10 KA_CLR; ECO-DOC-1 (U47 value text 0x25→0x21) proposed, baseline not edited |
| 1 | FMEA: internal pull-up + MODEL_ID faults | `R8_A16_02_MODEL_ID_FMEA.md` | done; new findings IR-A16-IOX-1 (pull-up min unspecified → LOW margin of 10k/15k lower resistors unproven), IR-A16-IOX-2 (open trace masks OK diagnostics) |
| 2 | NVS missing/corrupt/mismatch, arm prevention | FW-VAR-04 in A16-02 §4; `gen/a16_model_gate_ref.py`; `fw_vectors/fw_var04_vectors.csv` (2 304 vectors, 7 properties) | done (executable spec for Codex) |
| 3 | BOM/CPL integrity | `R8_A16_03_BOM_CPL_INTEGRITY.md`; V9–V13 in `gen/test_variant_manifest.py` | done: 0 failures, 15/15 + 9/9 mutations; real finding fixed (CPL rotation −90 → 270) |
| 4 | Safety-net equivalence scope | `a15/A15_SAFETY_NET_COMPARE.md` (scope section), A15 FMEA/ECO wording | done: connectivity-only claim |
| 5 | Server heartbeat / command lease | `R8_CODEX_HANDOFF_MODBUS_BUILDING_BUS.md` Rev D, MB-S9 + IT-20…24 | done (handed to Codex) |
| 6 | Native KiCad ERC/netlist/DRC | — | **pending: Mac still offline** (checked twice this round) |
| 7 | Mechanical insert + KEFA mating | — | **pending: housing CAD and KEFA drawing on the Mac** |
| 8 | A14 blockers (V-7, clamp timing, IR-PWR-07, E12, PCB B DRC) | `a15/R8_A15_06_STATUS.md` table | no closure this round; V-7 and IR-A16-IOX-1 both depend on vendor data (TI/Bourns/ADI enquiries still **not sent**, channel decision from PO) |
| RD-LITE-500 | Lite single-PCB study | `../rd_lite_500/R8_RD_LITE_500.md` (`rd_lite_500.py`) | done (study): target not reached at 500 units |

When the Mac reconnects: sync → PCB B DRC (A14-04) → candidate `svc_cpu_var1` ERC / netlist / `check_netlist.py` → place R30/R31, DRC → re-run `a16_iox_map_check.py`, `test_variant_manifest.py`, `a15_safety_compare.py` on the native export → housing inserts + KEFA mating.

## Update 2026-12-23 20:5x — Mac online (EVT blockers)
- Mac synced to 6c3957a, then 4362036 (bundle).
- **PCB B DRC (native KiCad 10, A14-04 follow-up):** 1 error, 66 warnings (silk only: 35 silk_over_copper, 22 silk_overlap, 8 silk_edge_clearance; 1 lib_footprint_mismatch = CNX ESP32 footprint, expected). Report `hardware/kicad/r8_claude/reports/a16/a16_svc_cpu_drc_before_J1move.rpt`.
- The error: **courtyards_overlap J1 (HRO TYPE-C-31-M-12) ↔ SW5**, 0.16 mm. Fix committed (4362036): J1 moved +0.25 mm in Y to (124.53, 118.0); board unrouted, nothing else touched; housing USB opening to re-check by 0.25 mm.
- **DRC re-run after the move, candidate ERC/netlist and R30/R31 placement: blocked** — the KiCad MCP scripting process on the Mac stopped ("Python process for KiCAD scripting is not running") after the first DRC; needs a restart of the KiCad MCP / Claude desktop app.

### PCB B DRC re-run after J1 +0.25 mm (native KiCad 10 on the Mac, 2026-12-23)
Report: `hardware/kicad/r8_claude/reports/a16/a16_svc_cpu_drc_after_J1move.rpt` (board file = commit 4362036, J1 at (124.530, 118.000)).
- Errors: **0** (before: 1 = courtyards_overlap J1 ↔ SW5, 0.16 mm; after the move the courtyards are ≈0.09 mm apart).
- Warnings unchanged item by item (compared with coordinates removed): 35 silk_over_copper, 22 silk_overlap, 8 silk_edge_clearance, 1 lib_footprint_mismatch (CNX ESP32, expected). No new clearance, courtyard or footprint finding.
- 206 unconnected_items in both reports: the board is unrouted, same set before and after.
- No DRC rule, severity or footprint was changed.
- **Still open:** the housing USB opening, plug insertion and mechanical tolerance check for the 0.25 mm shift. This is a mechanical check, not covered by DRC.

### IR-BOM-05 (reviewer on f747b8a): mutation harness fixed
- Finding confirmed: `test_bom_mutations.py` wrote netlist mutations to copies of the old A13 netlists (netdir/netprefix). `run()` merged DEFAULT, whose `netfiles` (A16/A14) took priority, so those mutated copies were never read.
- Fix: the harness copies `DEFAULT['netfiles']` (cpu `reports/a16/a16_svc_cpu_net.xml` sha256 91585e0529835f39, pwr `reports/a14/a14_svc_pwr_net.xml` sha256 73b019d5c4b365ff) into the temporary directory and passes `paths['netfiles']` explicitly. The integrity test now prints the netlist paths and hashes it read.
- Three netlist-only mutations added (cpu J1 MPN, pwr U9 LCSC, cpu R13 footprint). Each must fail with the specific "!= netlist" message. Proof: with the old behaviour (mutated copy not passed) all three are MISSED.
- Required-reason check added for the 9 consistent netlist+BOM(+AVL) mutations. Each must be rejected by its intended rule (approved-ECO, safety DNP, package, AVL without ECO, Proposed ECO), never by a plain netlist mismatch.
- Result: **51 mutations, 51 caught, 0 missed**; integrity 0 failures (24 OPEN unchanged); variant manifest 0 failures.

### Standard EVT native checks, PCB A (KiCad 10, Mac, 2026-12-23)
- **svc_pwr ERC: 0 errors, 0 warnings.**
- **PCB A DRC** (`reports/a16/a16_svc_pwr_drc.rpt`): **0 errors**. Warnings are silk only: 199 silk_over_copper, 199 silk_overlap, 9 silk_edge_clearance. 499 unconnected_items (board unrouted).
- **Native netlist** `reports/a16/a16_svc_pwr_net.xml` (sha256 a5b6d71352ec641f): 380 comps / 1152 pins, identical in pins, nets, values and footprints to the A14 export (byte hash differs only by export metadata).
- Re-run on native exports:
  - `a16_iox_map_check.py`: same single finding ECO-DOC-1 (U47 value text says 0x25; baseline not edited).
  - `a15_safety_compare.py` (now cpu + pwr A16): output unchanged.
- **Silk cleanup (408 warnings PCB A, 66 PCB B):** cosmetic, no electrical effect. It must still be done before fabrication, with labels moved and no rule waived. Planned with routing.
