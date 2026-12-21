# R8-SCH-C6-A4 — native ERC and netlist parity (2026-12-21)

Tool: KiCad 10 on the PO's Mac (KiCad MCP `run_erc`, `export_netlist`, `export_sch_pdf`). The committed `.kicad_sch` files are the
exact files that were checked: after ERC they were staged back from the Mac and compared byte-for-byte with the generator output (`cmp` = identical).

| Sheet | Generator | ERC errors | ERC warnings | Netlist comps / nets | Generator-map vs KiCad netlist |
|---|---|---|---|---|---|
| `svc_pwr.kicad_sch` — PCB A Power / Output / Safety | `gen/a4_pwr.py` | 0 | 0 | 272 / 181 | 0 mismatches (`NETCHECK_pwr.md`) |
| `svc_cpu.kicad_sch` — PCB B CPU / Communication / HMI | `gen/a4_cpu.py` | 0 | 0 | 43 / 61 | 0 mismatches (`NETCHECK_cpu.md`) |

B2B parity (PCB A J15 socket vs PCB B J2 header, read from the two KiCad netlists): 40/40 pins identical (`B2B_PARITY.md`).

How warnings reached 0 — no rule was disabled and no ERC setting was changed:
1. First run: 7 + 4 "symbol library 'CNX' not in configuration" — the two new sheets had no `.kicad_pro`; added project files next to the existing
   `sym-lib-table` (same fix as Core/Expansion), and refreshed `CNX.kicad_sym` with the new `74LVC32APW` box symbol.
2. "Label connected to only one pin" ×2 were real wiring defects and were fixed in the generators:
   - `RAIL_RB_X` (TCA9555 #2 P02) did not match the divider net name (`RAIL_RBX`) → rail-switch-B suffix renamed `_X`.
   - `RB_PWR_FLT` reached PCB B but no MCU pin (A3 also only had a test point) → now read by TCA9555 #2 P11 on PCB A; B2B pin 30 became GND.
3. B2B pin map re-ordered after review of adjacent-pin shorts (CPU_PRES1/2 were next to +3V3) — see `R8_SCH_A4_FMEA.md` §B2B.

ERC/netlist clean ≠ design verified. Safety closure still needs focused review and bench evidence (see open-item register).
