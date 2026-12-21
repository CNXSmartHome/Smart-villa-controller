# A8 native KiCad evidence (RD-A8-09)

Tool: KiCad 10 on the PO Mac, through the KiCad MCP (`run_erc`, `export_netlist`, `export_sch_pdf`), 2026-12-22.
The generated `.kicad_sch` files were staged back after ERC and compared byte-for-byte with the cloud generator output (`cmp` identical, both sheets).

| Check | PCB A `svc_pwr` | PCB B `svc_cpu` |
|---|---|---|
| ERC (KiCad 10) | 0 errors / 0 warnings | 0 errors / 0 warnings |
| Netlist parity (intended vs KiCad netlist) | 355 comps, 233 nets, 0 errors, 0 warnings | 59 comps, 83 nets, 0 errors, 0 warnings |
| B2B 2x36 pin parity (J8 vs J2) | 72 / 72 | |
| Symbol-pin vs footprint-pad map | 0 pin/pad mismatches; 1 footprint not in GitHub mirror (FNR6045S) | 0 pin/pad mismatches; 3 not in mirror (ESP32-S3-WROOM-1, USB4105, TS-1187A) |

Footprints missing from the stale GitHub mirror exist in the Mac KiCad 10 library (verified A7 with `search_footprints`/`get_footprint_info`; unchanged in A8).

One ERC finding was fixed during A8 rather than suppressed: `+3V3` carried a PWR_FLAG while the new TPS7B86 OUT pin is a power output (Power output - Power output). The PWR_FLAG on +3V3 was removed; no rule was changed.

Pinouts taken from manufacturer documents (A8 new parts):
- TLV431B DBZ: REF 1, CATHODE 2, ANODE 3 (TI SLVS139Z Table 4-1). The first A8 draft had K/A swapped; corrected before evidence was captured.
- TPS7B86-Q1 KVU: 1 IN, 2 EN, 3 GND/tab, 4 FB/NC, 5 OUT (TI SBVS362D Fig. 4-1). Footprint TO-252-5_TabPin3 ties the tab to pin 3.
- AO3401A / AO3400A: KiCad Transistor_FET symbols (G1 S2 D3), SOT-23.

KEFA footprints: CNX:KF2EDGRH-5.08-2x2P/2x3P/2x6P and -3.81-2x4P, load-checked with kicad-cli 7.0.11 (`fp upgrade` loads the library, `fp export svg` plots every footprint; SVGs in this folder).
They are dimension-based from the KEFA drawings on LCSC; no vendor STEP is available, so mechanical fit is NOT claimed.

IC exposed-pad check against manufacturer drawings: see docs/svc100_din_r8/a8/R8_A8_EP_CHECK.md.
