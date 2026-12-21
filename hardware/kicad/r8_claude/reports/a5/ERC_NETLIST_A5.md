# R8-SCH-C6-A5 candidate — native ERC and netlist parity (2026-12-21)

KiCad 10 on the PO's Mac (KiCad MCP). The committed `.kicad_sch` files are byte-identical (`cmp`) to the files that passed ERC.

| Sheet | Generator | ERC E / W | Netlist comps / nets | Generator vs netlist |
|---|---|---|---|---|
| `svc_pwr.kicad_sch` PCB A | `gen/a5_pwr.py` | 0 / 0 | 295 / 197 | 0 mismatches |
| `svc_cpu.kicad_sch` PCB B | `gen/a5_cpu.py` | 0 / 0 | 43 / 67 | 0 mismatches |

B2B 2×34 parity, PCB A socket vs PCB B header: 68/68 identical (`B2B_PARITY.md`). The adjacency rules (`docs/svc100_din_r8/calc/b2b_a5_check_out.md`) have no failures and no diagonal residual.

First A5 ERC run returned 1 error, "Output and Output connected". The cause was two TPS3808 RESET pins wired-AND on RAIL_OK; the library symbol types RESET as output. The fix was a design change, not a rule change:
- each supervisor now has its own net, RAIL_OK_A and RAIL_OK_B, each with its own pull-up;
- the two nets are combined in a 74LVC1G08;
- both nets are also read individually on TCA9555 #2 P12 and P13 (individual diagnostics).

No ERC rule or severity was changed.
