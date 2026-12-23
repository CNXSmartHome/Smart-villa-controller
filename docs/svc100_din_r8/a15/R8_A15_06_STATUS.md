# R8 A15 — Variant Review package: evidence index and status (items 1–12)

Baseline unchanged (svc_pwr / svc_cpu schematics and PCBs, R7I, canonical). Everything below is candidate or study, for Independent Review **before** merge into the engineering baseline.
Gates unchanged: Schematic Freeze, PCB fabrication, energizing, fault injection, 230 VAC, production tag/release, external upload — **NO-GO**.

| # | Reviewer item | Evidence | Status |
|---|---|---|---|
| 1 | ECO-VAR-1 opened, Prototype-5 = Standard full | `R8_A15_01_ECO_VAR1.md` §1 | done (candidate) |
| 2 | 100k pull-ups RB_RX/FA_RX + effect on Standard | `candidates/a15_var1/` (R30/R31), `A15_VAR1_CANDIDATE_CHECK.md`, ECO §2 | schematic candidate done; **KiCad 10 ERC/netlist + PCB placement/DRC pending (Mac offline)** |
| 3 | DNP table, R140 FIT, U47/DE/safety kept | ECO §3, manifest, test V2 | done |
| 4 | MODEL_ID 10/01/00, 11 invalid, fault cases | ECO §4, test V4, FMEA VF-9/10 | done |
| 5 | J5/J6/AUX2 closed; J1.3 NC, J1.4 GND | ECO §5 | text done; housing insert CAD + KEFA mating check open |
| 6 | BOM/CPL/FIT-DNP manifest + tests | `variants/`, `gen/a15_variants.py`, `gen/test_variant_manifest.py` (0 failures, 15/15 mutations); test_bom_integrity 0 failures, test_bom_mutations 48/48 | done (CPL marks R30/R31 NOT PLACED) |
| 7 | Variant FMEA, unpowered/miswire, truth-table comparison | `R8_A15_02_VARIANT_FMEA.md`, `A15_SAFETY_NET_COMPARE.md` (0 signal-net differences) | done (desk); bench truth table on one Lite unit after gate |
| 8 | L1 LAN Kit candidate | `R8_A15_03_LAN_KIT.md` §1 | done (candidate; second source + vendor isolation data open) |
| 9 | L2 PoE power HOLD | LAN Kit §2 (measurement plan) | HOLD |
| 10 | FW-VAR-01..03, FW-MB-01..06, OUT1–4/6 | `R8_A15_04_CODEX_HANDOFF_VARIANTS.md`, Modbus handoff Rev C | handed to Codex |
| 11 | Lite cost recalculated | `R8_A15_05_LITE_COST.md` (`lite_cost.py`) | done: 5.03–5.73 @500 own lot, 4.62–5.32 split, break-even ≈ 33 |
| 12 | A14 blockers | table below | open, no change this round |

## A14 blockers (item 12)
| Item | State | Next step | Needs |
|---|---|---|---|
| V-7 (Field/Room bus series protection, 57 V miswire) | OPEN — PTC Imax fails 45 cases; MAX13442E route studied (±80 V, needs 5 V via 2 spare B2B pins, low stock) | focused proposal: MAX13442E vs TBU/PTC+TISP network with worst-case table | vendor data (TI/Bourns/ADI enquiries **not sent**, channel decision from PO) |
| Clamp timing (IR-PWR-04) | OPEN — budget 6.1/9.6/11.0 µs from 3.559 V | transient simulation of TLV431 clamp + crowbar | simulation (no bench) |
| IR-PWR-07 (TPS26624 UVLO > 5 V abs-max in double fault) | OPEN — options listed in A14-02 | pick option + recompute | focused review |
| E12 antenna | decision — WROOM-1U or U1 to the left end recommended | PO/reviewer decision | decision |
| PCB B DRC re-run (ESP32 EP vias, USB-C HRO) | pending | DRC + BOM CSV regeneration for the USB change | Mac online |
| Lite does not change any of these; V-7 blocks Standard (J5/J6 exist), not Lite | | | |

## Pending on the Mac (when it reconnects)
1. Sync commits b35d3c2 … A15 into the r7-claude worktree.
2. PCB B: DRC (A14-04), then place R30/R31 (ECO-VAR-1 candidate PCB copy), DRC.
3. Candidate `svc_cpu_var1` ERC, netlist export, `check_netlist.py`, rerun `test_variant_manifest.py` on the real export.
