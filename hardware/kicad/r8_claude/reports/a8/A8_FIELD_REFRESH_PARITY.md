# A8 field refresh — schematic / PCB / netlist / BOM parity evidence (reviewer item 10)

Date 2026-12-22. KiCad 10 on the Mac (KiCad MCP run_erc / export_netlist) on the refreshed schematics in a scratch folder (_a8_refresh, CNX footprint lib copied so the lib table resolves).

| Check | pwr (PCB A) | cpu (PCB B) |
|---|---|---|
| MPN/Manufacturer/LCSC property values changed (in place, A8_FIELD_REFRESH_*.md) | 260 property value changes | 58 property value changes |
| UUID list identical (order + content) | yes | yes |
| Schematic bytes identical after masking the 3 properties | yes | yes |
| KiCad 10 ERC | 0 errors / 0 warnings | 0 errors / 0 warnings |
| Old vs new netlist (nets, nodes, comps, values, footprints, tstamps, sheet paths) | pwr: nets 233 identical=True; comps 355; refs with MPN/Mfr/LCSC change 203; problems 0 | cpu: nets 83 identical=True; comps 59; refs with MPN/Mfr/LCSC change 36; problems 0 |
| PCB pad nets vs new netlist (a8_pcb_net_parity.py) | svc_pwr.kicad_pcb: netlist pads 1102, mismatches 0, footprints missing | svc_cpu.kicad_pcb: netlist pads 284, mismatches 0, footprints missing  |
| B2B 72-pin parity | Result: 72/72 match | same |
| BOM vs netlist fields | 0 mismatches (stale-field column now empty) | 0 |
| test_bom_integrity rev 2 / mutations | 0 failures / 24 of 24 caught | |

The PCB files were not modified (they carry no MPN fields). No UUID, connectivity, value or footprint changed.
