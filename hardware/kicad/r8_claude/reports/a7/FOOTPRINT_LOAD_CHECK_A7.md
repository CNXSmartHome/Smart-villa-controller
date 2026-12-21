# CNX footprint library — load check independent of ERC (A7, 2026-12-22)

The reviewer asked for footprint loading to be checked by a path that does not go through ERC. ERC only checks that the library is listed in the configuration; it does not parse footprint files.

| Step | Tool | Result |
|---|---|---|
| 1 | KiCad MCP `place_component` on a scratch board (Mac, KiCad 10) with a project-local `fp-lib-table` | **Inconclusive.** The MCP could not resolve any project-local footprint, including a minimal control footprint (`MINI`). The test method does not work, so it says nothing about the files. |
| 2 | First generation (format version 20240108, `property` syntax) parsed with `kicad-cli 7.0.11 fp upgrade` | **Failed:** "Unable to load library". KiCad 7 cannot read a KiCad 8 format. |
| 3 | Generator changed to KiCad 7 format (20221018, `fp_text`), which KiCad 8–10 also read, then `kicad-cli 7.0.11 fp upgrade` | **Loaded and re-saved, all 5 footprints** |
| 4 | `kicad-cli fp export svg` (5 SVG files in this folder) and pad geometry read back from the re-saved files | Pitch 5.0 / 3.5 mm, drill 1.5 / 1.2 mm, pad Ø 2.5 / 2.2 mm, pad counts 2 / 3 / 6 / 3 / 4 — match the Phoenix data and the CNX pad rule |

**Still open**
- A visual check against the Phoenix dimensional drawing (pin-row position inside the 2.8 mm body).
- Load test in KiCad 10 itself (GUI footprint editor or PCB update from schematic).

# A7 schematic — native ERC and parity

| Sheet | ERC errors / warnings | Components / nets | Netlist check |
|---|---|---|---|
| svc_pwr | 0 / 0 | 307 / 209 | 0 mismatches |
| svc_cpu | 0 / 0 | 59 / 83 | 0 mismatches |

- B2B parity: 72/72 pins match.
- Changes from A6:
  - TPS26600 MODE (pin 6) is now unconnected. The netlist shows `unconnected-(U42-MODE-Pad6)`. That selects electronic circuit breaker with auto-retry, still a candidate.
  - J_PWR value text now reads "EVT: no loop-through".
- The committed files are byte-identical (`cmp`) to the files that were ERC-checked.
