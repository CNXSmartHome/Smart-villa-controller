# RD-A9-06 — EVT release planning (Prototype × 5) and A9 evidence

Baseline 2217b3e → A9 commits b4d57f4, 6385fbe, 8fc90b0, 5e4c640, aa32024 and this commit.
**Gates unchanged: Schematic Freeze, PCB fabrication, energizing, fault injection, 230 VAC, production tag, production release and external upload are all NO-GO.**

## 1. EVT blockers (must close before 5 prototypes can be built)

| # | Blocker | Why it blocks EVT | Owner / next step | Ref |
|---|---|---|---|---|
| E1 | V-7 direction: AC termination + bias DNP network, series element per leg on RB/FA/FB, option A (TBU) vs B (PTC) | Field-wired safety; F3/F4/F6/F7 and R14–R25 unresolved | Reviewer decision → schematic ECO → parts | RD-A9-02 |
| E2 | RoomBus bias policy (failsafe-only nodes) | Changes the RB default DIP setting at the RCU end | PO + Codex | RD-A9-02 §3 |
| E3 | ECO-PI-1: L1 33 µH Isat ≥ 2.34 A, C7 22 µF/25 V, C9 150 µF (or the 120/10 fallback with a loop check); C9 is unassigned | No 3V3 bulk part; inductor saturation risk | Reviewer decision on the Table 8-1 vs charge-sharing conflict | RD-A9-03 |
| E4 | SVC-200 +3V3 coincident peak 501 mA | Outside the TPS7B86 ROC | measurement or hold-up check; a Codex TX-sequencing rule may help but is not accepted as the only protection | RD-A9-03 |
| E5 | ECO-DEC-1: 25 of 41 PCB A +3V3 ICs have no dedicated 100 nF | Logic/latch reliability (safety chain) | Schematic ECO, focused review (touches safety logic) | RD-A9-05 §2 |
| E6 | Pre-existing DRC errors: ESP32 thermal vias 0.2 mm, USB-C NPTH clearance, VSSOP-8 0.15 mm pad gap | Fab rule vs footprint; no rule relaxation allowed | Footprint choice / CM capability confirmation | RD-A9-05 §3 |
| E7 | Routing + DRC clean + reviewer Schematic Freeze gate | Not started (no routing yet) | after E1–E6 | — |
| E8 | KEFA / B2B mating drawings, incoming inspection; bottom-side SMD under THT terminals (solder process) | Mechanical mating and assembly | PO supplies drawings/STEP; CM process check | RD-A9-05 §1, §4 |
| E9 | EVT sourcing: DMPH6050SSDQ-13 consignment/RFQ; C667134 stock record | Parts outside the JLC DB | PO authorisation | RD-A9-04 |
| E10 | Own 3D-printed enclosure model fitted to the placement | Housing for EVT | after placement freeze | OI-A8-28 |

**Not** blockers for EVT 5: R100/R500 stock shortfalls (8 / 9 lines), alternates qualification, cost reduction, quotes, B2B second source. These are tracked as R100/R500 improvements in RD-A9-04. No new features were added.

## 2. Backups / checkpoints (R7I and earlier)
- R7I (`docs/svc100_din_evt_r7/engineering/r7_claude/r7i/`, 37 files, last change 6c6401a): **unchanged** by A9. SHA-256 per file in the manifest below.
- Checkpoint commits kept on the branch (no tags created, no force push): A8 baseline 2217b3e, A8 BOM round 1 d72a7be, A8 schematic 5e9c212 and earlier.
- A full git bundle of the branch is placed on the Mac in `_review_export/` (outside git), with the bundle SHA-256 recorded.
- Firmware, canonical and R7I files: no change (checked with `git diff 2217b3e HEAD`).

## 3. Evidence pack

| Evidence | Result | File |
|---|---|---|
| Native ERC (KiCad 10) baseline | svc_pwr 0/0, svc_cpu 0/0 | (run on the Mac, MCP `run_erc`) |
| Native ERC (KiCad 10) V-7 candidate | 1 error (GND not driven, candidate sheet) → PWR_FLAG added → 0/0 | `candidates/a9_v7/reports/svc_v7_candidate_check.md` |
| Fresh netlist parity (A9 export vs A8 netlist) | pwr 233 nets identical, 355 comps; cpu 83 nets identical, 59 comps; 0 field changes; 0 problems | `reports/a9/a9_svc_{pwr,cpu}_net.xml`, `_check.md` |
| PCB pad-net parity vs fresh netlist | pwr 1102 pads 0 mismatches, cpu 284 pads 0 mismatches (baseline and both trials) | — |
| BOM regression | 0 failures, 8 OPEN notes; unresolved FIT 11 / 17; mutations 34/34 (incl. the reviewer's 4 IR-BOM-03 cases) | `a9/a9_01_*.out` |
| Copper / PCB change scope | baseline `svc_pwr.kicad_pcb`, `svc_cpu.kicad_pcb` **unchanged**; trial copies only in `trials/a9_place/`; no routing; DRC rules unchanged | `trials/a9_place/drc_*.rpt` |
| SHA-256 manifest | all A9 files + R7I tree | `A9_SHA256_MANIFEST.txt` |
