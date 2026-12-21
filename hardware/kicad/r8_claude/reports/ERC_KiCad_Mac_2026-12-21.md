# KiCad ERC — run on the Mac (open item S9)

- Tool: KiCad installed on the Mac (via the KiCad MCP `run_erc`), 2026-12-21. Schematics generated with KiCad 7.0.11 libraries.
- Files: `svc_core.kicad_sch`, `svc_expansion.kicad_sch` (rev R8-SCH-C6-A1).

## First run (commit 990accc)
| Board | Errors | Warnings |
|---|---|---|
| Core | 6 | 21 |
| Expansion | 4 | 11 |
Errors found and fixed (A1):
1. TPS4H160B paired OUT pins (27/28, 25/26, 17/18, 15/16) both typed *output* → "Output and Output connected" ×4 per board. Fix: second pin of each pair typed *passive* (same physical net, one IC).
2. TPS26600 OUT pins 15/16 both *power_out* + PWR_FLAG on 24V_RB → "Power output and Power output connected" ×2. Fix: pin 16 *passive*, PWR_FLAG on 24V_RB removed (pin 15 is the source).
Warnings fixed: footprint names not found (`L_Bourns_SRR6028` → `L_Bourns-SRN6028` [VERIFY inductor MPN]; DIP switch → `SW_DIP_SPSTx04_Slide_6.7x11.72mm_W8.61mm_P2.54mm_LowProfile`); "library CNX not in configuration" → `CNX.kicad_sym` + project `sym-lib-table` + `.kicad_pro` added.

## Second run (A1)
| Board | Errors | Warnings |
|---|---|---|
| Core | **0** | 12 |
| Expansion | **0** | 8 |
Remaining warnings are all "Symbol … doesn't match copy in library" (74LS08, 74LVC1G32, MMBT3904, 2N7002, LED, USB_C_Receptacle_USB2.0_16P, THVD1400D): the embedded symbols come from the KiCad 7 library, the Mac has a newer library. Pin numbers and types were compared against the Mac library for 74LVC1G32, 74LS08, MMBT3904, 2N7002 and LED: **identical**. THVD1400D is a derived symbol (standard RO/RE/DE/DI/GND/A/B/VCC 1–8 pinout, checked in the KiCad 7 library). Not updated from library (no blanket library updates without review).
