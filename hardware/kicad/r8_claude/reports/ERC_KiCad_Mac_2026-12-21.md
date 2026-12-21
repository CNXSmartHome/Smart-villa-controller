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

## Third run — Schematic A2 (R8-SCH-C6-A2, 2026-12-21)
Generator now reads the **KiCad 10.0 libraries of the Mac** (`KICAD_SYMBOL_DIR`), so the embedded symbols are the same as the library used by ERC. Box symbols now carry the real MPN pinout: `THVD2410DR` (SOIC-8, SLLSF20B pinout 1 R, 2 RE̅, 3 DE, 4 D, 5 GND, 6 A, 7 B, 8 VCC) and `74LVC08APW` (TSSOP-14, Nexperia/TI standard quad-AND pinout). TPS26600 now uses the library symbol `Power_Management:TPS26600PWP`.

| Board | Errors | Warnings | sha256 of the file checked |
|---|---|---|---|
| Core | **0** | **1** | `6f423813c19392ec028b81756e9a418c6e57503de8d2176ee20cb3eb95e0a4a2` |
| Expansion | **0** | **2** | `edd3e56c2c29fe1b4094edf2fafa44f5f24212566ba1d315b0e7a8337e9891d2` |

Remaining warnings (not suppressed, no rule changed):
| # | Board | Warning | Review |
|---|---|---|---|
| W1 | Core Q3, Exp Q3 | `MMBT3904` doesn't match copy in library `Transistor_BJT` | In the KiCad 10 library MMBT3904 is a **derived** symbol (`extends "Q_NPN_BEC"`). The generator flattens derived symbols into one embedded symbol; KiCad compares the flattened copy with the derived library entry and reports a difference. Pins 1 B, 2 E, 3 C (types input/passive) are identical to the library parent. Electrical impact: none. Fix path (A3): embed the parent + derived pair the way KiCad saves them. **Open, documented.** |
| W2 | Exp Q4 | `2N7002` doesn't match copy in library `Transistor_FET` | Same cause (2N7002 extends a parent symbol). Pins 1 G, 2 S, 3 D identical. **Open, documented.** |

All 17 A1 "doesn't match library" warnings for 74LS08 / 74LVC1G32 / LED / USB-C / THVD1400D are gone because those symbols were replaced (MPN box symbols) or are now taken from the same KiCad 10 library.

Pin-to-net verification (generator intent vs KiCad-10 netlist exported on the Mac, `gen/check_netlist.py`): **Core 235 components / 153 nets — 0 errors, 0 warnings; Expansion 114 / 82 — 0 errors, 0 warnings** (`svc_core_netcheck.md`, `svc_expansion_netcheck.md`).

Note: the generator makes random UUIDs on each run; the committed `.kicad_sch` files are byte-identical to the files that were ERC-checked (sha256 above).

## Fourth run — Schematic A3 (non-safety corrections only, 2026-12-21)
Changes: (1) generator keeps child-only properties (e.g. `ki_fp_filters`) when flattening derived library symbols — this was the cause of the MMBT3904 / 2N7002 "doesn't match library" warnings; (2) J5 (water-meter pulse input) footprint changed from Phoenix MPT 2.54 mm to `Connector_Phoenix_MC:PhoenixContact_MC_1,5_3-G-3.81_1x03_P3.81mm_Horizontal` to match the BOM part WJ15EDGRC-3.81-03P-14-00A (C8406, 3.81 mm). No rule changed, no warning excluded, no safety-critical circuit touched.

| Board | Errors | Warnings | sha256 |
|---|---|---|---|
| Core | **0** | **0** | `22c96789a23744450d436d286258a41210a3f0aa97631550607d361e470bd0ac` |
| Expansion | **0** | **0** | `c5636052de5c7e9fa17ecc8a3957b2fd5de92497147765a49a3c9bac3571aaab` |

The `.kicad_sch` files staged back from the Mac after ERC are byte-identical to the committed files (`cmp`). Netlist parity (KiCad-10 netlist exported on the Mac vs generator intent): Core 235 / 153 — 0 errors, 0 warnings; Expansion 114 / 82 — 0 errors, 0 warnings.
