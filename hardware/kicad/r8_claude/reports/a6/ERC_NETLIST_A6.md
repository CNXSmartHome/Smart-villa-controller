# R8-SCH-C6-A6 candidate — native ERC, netlist parity and B2B parity (2026-12-21)

All checks were run with KiCad 10 on the PO's Mac. The committed `.kicad_sch` files are byte-identical (`cmp`) to the checked files.

| Sheet | Generator | ERC E / W | Comps / nets | Generator vs netlist |
|---|---|---|---|---|
| `svc_pwr.kicad_sch` PCB A | `gen/a6_pwr.py` | 0 / 0 | 307 / 208 | 0 mismatches |
| `svc_cpu.kicad_sch` PCB B | `gen/a6_cpu.py` | 0 / 0 | 59 / 83 | 0 mismatches |

**B2B 2×36.** Parity is 68+4 = 72/72 identical (`B2B_PARITY.md`). The adjacency and diagonal rules pass with 0 failures (`docs/svc100_din_r8/calc/b2b_a6_check_out.md`). GSENSE gets the same NC-guard rule as the presence pins.

**Run history.**
1. The first A6 run had **11 warnings**, all "footprint library 'CNX' not in configuration". The T6 terminals now reference CNX footprints.
2. The fix was real footprint files: `footprints/CNX.pretty` (5 PST footprints from Phoenix data), plus `fp-lib-table`.
3. The re-run was 0/0.

Before the run, two single-pin nets were found in the generator map and fixed:
- **SHLD2 / SHLD3.** Shield continuity now runs through the PTDA second connection. The PCB pin is NC. Shield bonding is marked [REVIEW].
- **SEEN_x Q outputs.** Unused; only Q̄ is used. They are now NC.

No ERC rule or severity was changed.

**Not yet checked:** whether the CNX footprint files load in the KiCad footprint editor and PCB. The MCP footprint-info call could not resolve a project-local library. This will be checked at board sync.
