# R7I change control (EVT freeze)

**Frozen baseline:** commit `4f74c5f` (hardware `7f0db57`).
- Main PCB sha256: see `../r7i/evidence/R7I_SHA256.txt`.
- Package `R7I_mfg_pkg.zip` sha256 `6c1c82c8…274d`.

## Allowed to change in R7I only if
1. There is a defect that **blocks safety or manufacturing** (found by the assessor, DFM, the bench, or a hardware-interface conflict), **and**
2. The user approves an ECR in writing first.

Not reasons for a change: new functions, cost reduction, cosmetics, the LAN variant, the relay-LED expander, RTC (these are Future Improvements).

## ECR procedure (every time)
| Step | Requirement |
|---|---|
| 1 | Record it: what / why / which blocker / which gate it touches |
| 2 | Work in a candidate folder (`hardware/kicad/candidates/…`). Do not touch the baseline |
| 3 | DRC (no rule suppressed), ERC, netlist parity, copper diff (MAINS must not change unless approved separately), `bom_integrity.py` (all variants), no-net audit |
| 4 | If it touches MAINS / insulation → the assessor checks it again |
| 5 | If it touches the interface → update `SVC100-HARDWARE-INTERFACE.md` + notify Codex in AI_TASK_QUEUE |
| 6 | User approves → merge → name it R7I.n (R7I.1, R7I.2) → export the package again + a new SHA-256 manifest |
| 7 | Mark the old package SUPERSEDED |

## Integrity check before every send (by Claude)
- `shasum -a 256 -c R7I_SHA256SUMS.txt` → all OK.
- `pkg_audit.py` → 0 mismatches.
- The board file sha matches `R7I_SHA256.txt`.

## ECR log
| # | Date | Description | Result |
|---|---|---|---|
| — | — | (none) | — |
