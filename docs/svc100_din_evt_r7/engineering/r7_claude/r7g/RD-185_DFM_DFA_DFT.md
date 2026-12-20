# RD-185 — DFM / DFA / DFT (offline)

All checks were run on the Mac from the R7G files. Script: `evidence/scripts/rd185.py`. Result: `R7G_RD185_checks.json` (in the package). **Nothing was sent to a fabricator.**

## 1. Fabrication (DFM)
| Item | Main (6 L) | LAN adapter (2 L) | HMI (2 L) |
|---|---|---|---|
| Outline | 100.0 × 85.0 mm | 32.0 × 19.2 mm | 80.1 × 24.0 mm |
| Thickness (job file) | 1.538 mm (stack-up) | 1.6 mm | 1.6 mm |
| Min. track / space (project rules) | 0.16 / 0.20 mm (pad 0.15 mm) | idem | idem |
| Min. drill | 0.20 mm (12 vias); 0.30 mm × 323 | 0.70 mm | 0.40 mm |
| PTH drill table (count) | 0.2×12, 0.25×5, 0.3×323, 0.4×14, 0.6×8 (4 round + 4 J5 slots), 0.7×16, 0.75×10, 1.0×2, **1.1×18 (incl. RV1)**, 1.2×11, 1.3×9, 1.5×4 | 0.7×16, 1.0×12 | 0.4×10, 0.75×10, 1.0×2 |
| NPTH | 0.65×2 (J5), 3.2×3 (H1–H3) | — | 2.2×4 |
| Drill file ↔ board holes | match | match | match |
| Gerber set | complete, all files end `M02` | complete | complete |
| DRC (errors / warnings / unconnected / parity) | 0 / 6 intentional / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 8 / 0 / 0 (§4) |

**Fab notes to state at quotation:**
- 6-layer stack-up as in the job file;
- finished-hole tolerance ±0.08 mm (RV1 1.1 mm);
- 0.20 mm mechanical vias;
- IPC-6012 class 2;
- no via-in-pad filling required;
- Isolation slots/keep-outs are not to be "optimised" by the fabricator (no DFM auto-edits on the MAINS area).

## 2. Panelisation (recommendation, no file change)
- Main board has **no fiducials** and no tooling holes on the board. Use a panel with **5 mm rails** on the long sides, carrying:
  - 3 global fiducials per side, both sides (two-sided SMT);
  - 4 × Ø2.0 mm tooling holes.
- Parts within 3 mm of the edge: TP6 2.45, J5 2.7 (USB-C overhang side), R55 2.88, C9 2.95 mm. Use **tab-routing with mouse-bites**, not V-score, on that edge; no tabs within 3 mm of J5.
- MAINS-side edge (J1): tabs only outside the J1 body width, so that no breakout burr is left inside the creepage path at the terminal.
- LAN adapter and HMI: panelise separately (2-layer). The HMI has 4 × M2 holes that can serve as tooling.

## 3. Assembly (DFA)
| Item | Finding | Action |
|---|---|---|
| Sides | main: 63 SMD top, 90 SMD bottom, 13 THT parts (top) + U2 thermal-via pads | reflow bottom first (lighter side), then top |
| THT with bottom SMD | J1–J3, J5 shell, J6, J9, JP1, K1–K4, PS1, RV1 on top; 90 SMD on the bottom | **selective soldering** or wave with a selective pallet; no open wave |
| DNP | BT1, U5, C25, D39 (board attribute = BOM, checked) | **R7F 21-part DNP list was wrong (RD-181 §5)**; the R7G BOM is grouped with DNP and checked |
| BOM format | manufacturer and MPN split into two columns in `*_bom.csv` | done |
| CPL | DNP excluded, 165 rows (main), side/rotation consistent | done |
| Bottom-side rotation | KiCad CPL: bottom viewed from top, do not mirror rotation. First-article pin-1 check list in RD-181 §3 | at quotation |
| HMI J7 | stored as an X-mirrored bottom footprint (same class as the R7E fix on the main board). Copper and pin numbering are correct and silk/fab are consistent with the copper, but the CPL rotation for J7 is 0° where the canonical value is 180°, and the 3D view is wrong | J7 is THT and hand-placed: follow the silk/fab key. Normalisation is optional and attribute-only; **not done**, because the HMI project was outside R7G edits. Report only |
| HMI J8 (OLED pads) | DNP in the schematic, no DNP attribute on the board, so the CPL would place it | CPL in the package filtered to exclude J8 |
| HMI warnings | 3 × non-mirrored text on the back layer (J7 texts), 5 × footprint/library mismatch (M2 holes board_only, J7 as above) | cosmetic / as above |
| Heavy parts | PS1 about 40 g, relays about 4 g each: THT, top | no adhesive needed |

## 4. Test (DFT)
- 30 test points, **all on the bottom**, Ø1.5 mm pads, minimum pitch 2.74 mm (TP20–TP24). That suits P75-series pogo pins.
- Covered nets:
  - supplies: +5V_PSU, +5V, +3V3, VBUS, PSU_OK, PSU_SENSE, USB_EN, EN;
  - boot/UART: IO0, U0TXD/RXD;
  - RS-485: RS485_TX/RX, RS_A/B;
  - relays: RLY_5V, RLY_INH, RLY_ARM, ARM_Q, GATE1–4, COIL1–4;
  - inputs and ground: PULSE, GND ×2.
- **No MAINS net has a test point** (correct).
- Not on test points, reached through connectors in the fixture: DI1–DI4 (J3, push-in), RS-485 bus (J2, push-in), HMI lines (J6), LAN (J9), USB (J5).
- No test points for SDA/SCL, LED_STAT or BTN_SET. They are reached via J6 with a test HMI. Optional for a later revision: TPs on SDA/SCL.
- Fixture concept: RD-187.
