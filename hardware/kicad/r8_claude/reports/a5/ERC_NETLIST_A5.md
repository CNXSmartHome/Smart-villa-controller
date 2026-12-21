# R8-SCH-C6-A5 candidate — native ERC and netlist parity (2026-12-21)

KiCad 10 on the PO's Mac (KiCad MCP). The committed `.kicad_sch` files are byte-identical (`cmp`) to the files that passed ERC.

| Sheet | Generator | ERC E / W | Netlist comps / nets | Generator vs netlist |
|---|---|---|---|---|
| `svc_pwr.kicad_sch` PCB A | `gen/a5_pwr.py` | 0 / 0 | 285 / 187 | 0 mismatches |
| `svc_cpu.kicad_sch` PCB B | `gen/a5_cpu.py` | 0 / 0 | 58 / 79 | 0 mismatches |

B2B 2×34 parity, PCB A socket vs PCB B header: 68/68 identical (`B2B_PARITY.md`). The adjacency rules (`docs/svc100_din_r8/calc/b2b_a5_check_out.md`) have no failures and no diagonal residual.

First A5 ERC run returned 1 error, "Output and Output connected". The cause was two TPS3808 RESET pins wired-AND on RAIL_OK; the library symbol types RESET as output. The fix was a design change, not a rule change:
- each supervisor now has its own net, RAIL_OK_A and RAIL_OK_B, each with its own pull-up;
- the two nets are combined in a 74LVC1G08;
- both nets are also read individually on TCA9555 #2 P12 and P13 (individual diagnostics).

No ERC rule or severity was changed.

**Second A5 run (after LC-1 and DFT changes).** Three changes were made:
- The RB, FA and FB termination/bias DIP switches and their 120R, 604R and 560R networks moved from PCB A to PCB B, where they can be reached from the front.
- The bias resistors became 0805.
- Test points were added on RAILA_SNS, RAILB_SNS and OUT_FAULT_N.

Result: ERC 0/0 on both sheets. The generator-vs-netlist check found 0 mismatches. The B2B pinout is unchanged, 68/68.

**Third A5 run (ECO-7 SOA sequencing).** Driver enables are now gated by the rail supervisors:
- EN_A = KA_EN1 · RAIL_OK_A drives the OUT1–4 AND gates.
- EN_B = KA_EN1 · RAIL_OK_B drives the OUT5/6 AND gates (SVC-200 only).

Drivers therefore cannot load a rail switch while it is still ramping. Result: ERC 0/0, generator-vs-netlist check 0 mismatches, B2B 68/68.
