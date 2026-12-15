# EVT-R4b - main PCB layout status (2-layer first, 4-layer fallback)

Evidence classes: G native KiCad 10.0.4 / generated, C computed, A assumption, M measurement required.

## 1. As received (ChatGPT R4 trial), native KiCad DRC (G)

| Board | Errors | Detail |
|---|---|---|
| 4L `svc100_din_main_evt` | 5 | 1 short ETH_INT-ETH_MISO at (143.96, 95.25) (R122 on top of R132), 1 solder-mask bridge (same spot), 3 courtyard overlaps (U17/C61/C62 area) |
| 2L `R4_2L_FEASIBILITY_ONLY` | 5 | identical (same placement) |

Both: 0 SELV tracks, 99 MAINS segments + 4 vias.

## 2. R4b placement (both candidates identical, G)

J9 keyed header at the right edge (pin 1 at 141.0, 95.5), U17 + C60-C62 at 130-136 / 92-99, U18 + C63 + R121-R127 + R132 at 128-137 / 105-122. Layout script: `layout_scripts/r4_lan_place.py`.
DRC after placement, unrouted: **0 errors** on both boards (only silk/library warnings).

## 3. MAINS copper and insulation rules (G)

- MAINS copper (AC_L, AC_LF, AC_N, COM, COM_F, OUT1-4): 103 items, **identical** to EVT-R3 e376d57 on both boards (mains_identity.py).
- `.kicad_dru` md5 2ff14115... identical to R3 (8.5 mm R clearance/creepage, F1/F2, H* 8.5 mm, J1 spacers). `.kicad_pro` min hole 0.2 / hole clearance 0.15 restored before every DRC.
- Routed drafts: **0 clearance, creepage, hole-clearance or edge errors** on both boards (DRC JSON in this folder). Clearances were not reduced.

## 4. Autorouting attempt (Freerouting 2.1.0, 22 min each, same placement, same widths: default 0.2, FIELD 0.25, POWER 0.4, via 0.6/0.3)

| | 2-layer | 4-layer |
|---|---|---|
| Freerouting best / last pass unrouted | 95 / 137 | 87 (last) |
| Missing pad links after import + zone fill (conn_check.py, independent) | **140 in 77 nets** | **116 in 58 nets** (27 of them GND pads still needing a via to In1) |
| Isolated copper islands | 83 | 137 (mostly In2 / outer pour slivers) |
| Starved thermals (errors) | 6 | 14 |
| GND reference for SPI/USB/RS485 | B.Cu pour cut into islands by tracks | continuous In1 plane |

conn_check.py controls: fully routed EVT-R3 HMI board = 0 missing (positive control); same board with 3 segments deleted = 1 missing on H_BTN (negative control).
The KiCad DRC call available here does not report unconnected items, hence the independent count.

## 5. Decision against the R4 instruction "attempt 2 layers first, keep 4 layers if SI/EMC/routing cannot be met"

2 layers: NOT achieved. Routing incomplete (140 links) and the only GND reference would be a fragmented B.Cu pour under the ESP32, the 20 MHz SPI and USB. Class C/G.
Recommendation: **retain 4 layers** (In1 continuous GND). This is a recommendation for reviewer decision, not a release.

## 6. What remains (honest status)

- Main board: NOT fully routed in either candidate. The SELV circuitry is still packed into ~60 % of the board while the area freed by the 33 removed LAN parts (x 128-148 mm) is mostly empty. Next step: re-place the SELV groups (USB/CH340C, RS485, DI) into the freed area, then route critical nets manually (ESP32 SPI, USB D+/D-, buck loop, relay drivers) and autoroute the rest. GPIO map unchanged.
- HMI board: unchanged from R3 (fully routed, DRC 0).
- DFM items carried over from R3 (fiducials, silkscreen, panel, stack-up quote) still open.
