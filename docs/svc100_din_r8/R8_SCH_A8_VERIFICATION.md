# R8-SCH-C6-A8 — verification record (Claude hardware)

Branch `hardware/svc100-din-r8-claude`, based on A7 `dd2da6a`. Per-topic commits are listed in `A8_SHA256_MANIFEST.txt` together with the file hashes.
This record says what was checked and with what tool. It is **not** a safety approval and makes no production-readiness claim.

## Native KiCad evidence (RD-A8-09)
| Check | Result | Evidence |
|---|---|---|
| KiCad 10 ERC, PCB A | 0 errors / 0 warnings | Mac KiCad 10 via MCP; `reports/a8/KICAD_EVIDENCE_A8.md` |
| KiCad 10 ERC, PCB B | 0 / 0 | same |
| Generated file = file checked by KiCad | `cmp` identical after staging back | same |
| Netlist parity PCB A / B | 0 errors, 0 warnings (355 comps / 233 nets; 59 / 83) | `reports/a8/NETLIST_PARITY_A8_*.md` |
| B2B 2×36 pin parity | 72 / 72 | `reports/a8/B2B_PARITY_A8.md` |
| Symbol pin ↔ footprint pad | no mismatches; 4 footprints not in the stale GitHub mirror, present in the Mac KiCad 10 library | `reports/a8/PAD_MAP_A8_*.md` |
| CNX KEFA footprints load | kicad-cli 7.0.11 `fp upgrade` loads the library; `fp export svg` plots all 9 | `reports/a8/KF2EDGRH-*.svg` |
| IC exposed pads vs manufacturer | 2 mismatches (TPS4H160, TPS26600) — **open** | `a8/R8_A8_EP_CHECK.md` |
| Rules changed / warnings suppressed | none. One ERC error (Power output – Power output on +3V3) was fixed by removing the PWR_FLAG, not suppressed. | — |

## Reviewer items
| RD | Asked | Done in A8 | Status |
|---|---|---|---|
| RD-A8-01 | real margin on 30 µs, threshold/tolerance, fast-OFF, B-16 plan | 100 nF + 220 Ω fast-OFF; ≥ 93 µs rejection (3.1×), ON ≤ 528 µs, OFF ≤ 60 µs; B-16 plan written | DONE (CAD); thresholds partly [VERIFY]; bench OPEN |
| RD-A8-02 | no auto re-arm after rail fault; missed-latch | EN gated by SEEN_K·SEEN_x; re-arm needs FLT_REL + KA | DONE (CAD); common-cause residual → reviewer |
| RD-A8-03 | CB / CL / CL-latch comparison, no typical-as-bound | R_MODE DNP/0R/402k; comparison table, typical only | DONE (CAD option); B-tests OPEN |
| RD-A8-04 | keep guarded B2B, no parity, no WATER move, no strapping GPIO; residual coverage | unchanged; residual table | DONE |
| RD-A8-05 | option B + crowbar as real schematic; budget, SOA, cutoff, latch, common cause | drawn; budget marginal; SOA [VERIFY]; latch supply fixed (4.7 kΩ) | DONE (CAD); several [VERIFY] |
| RD-A8-06 | TBU recovery, TVS stress, 3V3 backfeed on miswire | bias OFF: no stress; bias ON: 560 Ω overstress + OV latch | analysed; ECO-9R OPEN |
| RD-A8-07 | KEFA two-level; drawing, plug, cert, derating, MPN, LCSC, STEP | footprints from drawings; LCSC C577720/C577721/C577724/C577686; plugs C2922831/2/5, C2922805; J_PWR no loop-through | partly; cert/derating/STEP OPEN |
| RD-A8-08 | preliminary placement in BC 107.6 U22 | dimension-based placement + SVG; **PCB B ≤ 35.7 mm deep** finding; B2B-1 standard 2×36 pair, board gap 11.0 mm (KiCad ERC 0/0 re-run, parity 72/72) | preliminary; KiCad PCB placement and STEP checks OPEN |
| RD-A8-09 | KiCad 10 ERC, parity, B2B, footprint load, pad map, EP check | see above | DONE except EP mismatch |
| RD-A8-10 | BOM/cost 5/100/500/1000 incl. plugs; separate enclosure, assembly, PSU, relays | `R8_SCH_A8_BOM.csv`, `calc/bom_a8_out.txt` | DONE ([ESTIMATE]) |
| RD-A8-11 | ECO-3R, ECO-7, PT-07 | new ECO-3R finding (≈ 35 mA into 3V3); PT-07 backfeed via HSD body diode | analysed; OPEN |

## Cost snapshot (all [ESTIMATE] except LCSC-listed lines; not a quote)
| | PCBA @100 | PCBA @1000 | Reviewer target (PCBA) |
|---|---|---|---|
| SVC-100 | $32.53 | $24.26 | ≤ $40 |
| SVC-200 | $39.82 | $30.11 | ≤ $48 |

These are within target on estimates only; **not a PASS** until quotes exist. Enclosure, external PSU and interface relays/contactors are listed separately in `calc/bom_a8_out.txt`.

## Not done / not claimed
- no KiCad `.kicad_pcb` placement yet (OI-A8-22);
- no mechanical fit (no STEP);
- no bench or physical test of any kind;
- no change to firmware, R7I, canonical, LAN/W5500 or 230 VAC parts;
- no production tag; no upload of files off the machine.
