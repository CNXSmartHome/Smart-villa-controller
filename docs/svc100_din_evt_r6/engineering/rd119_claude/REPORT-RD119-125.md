# SVC-100 EVT-R6 — six-layer engineering trial (RD-119..125), Claude

**Status: NOT complete. The six-layer candidate does not pass RD-123.**

## UPDATE 2026-12-19 09:05: native check of W6 (KiCad 10.0.4, refill + save + DRC)
| Check | Result |
|---|---|
| Unconnected | **9**: CC2, ETH_MISO, ETH_MOSI, ETH_RST, ETH_SCLK, LAN_MOSI_B, LAN_SCLK_B, RTS ×2. No GND, +3V3 or power links open |
| Electrical errors | **3 starved_thermal**: J5 shield pad (B.Cu) and J6.6 GND (F.Cu, B.Cu). Clearance, hole and short errors: 0 |
| Dangling | 5 stubs of 0.07–0.10 mm (COIL3, EN, RLY_INH) to clean |
| Fresh schematic netlist (kicad-cli) vs W6, strict both ways | **PASS**, 0 differences |
| iso_check on native fills, all 6 layers | **PASS-SCREEN**: min 8.500 mm on F/In1/In3/In4/B, 8.522 mm on In2; nothing inside MAINS_ISO |
| MAINS 103/103, buck 9/9, footprints moved 0 | IDENTICAL |

- Best board W6: 9 open links (container count), not natively verified because the Mac bridge kept disconnecting.
- Last natively verified six-layer board: S9 (P0 complete). Native DRC: 0 errors; 32 unconnected, all signal nets.
- No PASS claimed. Fabrication and physical energization: NO-GO. Not production ready.
- C3b (`bd15d28`), the canonical branch (`f2e5add`), the Codex lock and SVC-200/RoomBus are untouched.

## RD-119 Separate candidate
- The six-layer boards live in `hardware/kicad/rd97_claude/L6/` (untracked trial folder) and in this package.
- `mk6l.py` builds the six-layer board from C3b. It changes only:
  - the layer table and stack-up;
  - the +3V3 pour (In2 → In3);
  - a new GND pour on In4 (copy of the In1 outline);
  - MAINS_ISO extended to all six layers.
- `verify.py` on every candidate:
  - MAINS 103/103 IDENTICAL;
  - buck SW/BST 9/9 IDENTICAL;
  - footprints moved 0;
  - pad-net changes 0;
  - zone definitions identical to the L6 base.

## RD-120 Manufacturer stack-up: obtained
JLCPCB **JLC06161H-7628**, `evidence/stackup_JLC06161H-7628.json`. Sources: the JLCPCB impedance-template API and the quote-page stack-up dialog.

| Layer | Role | Copper | Dielectric to next layer |
|---|---|---|---|
| L1 F.Cu | SIG | 1 oz | 7628 prepreg 0.2104 mm, Er 4.4 |
| L2 In1 | GND | 0.5 oz | core 0.40 mm, Er 4.36 |
| L3 In2 | SIG | 0.5 oz | 7628 prepreg 0.2028 mm, Er 4.4 |
| L4 In3 | +3V3 | 0.5 oz | core 0.40 mm, Er 4.36 |
| L5 In4 | GND | 0.5 oz | 7628 prepreg 0.2104 mm, Er 4.4 |
| L6 B.Cu | SIG | 1 oz | — |

- **Finished thickness 1.5544 mm**, against 1.60 mm on the 4-layer board. This needs a mechanical check of the DIN/enclosure slot.
- JLCPCB marks this stack-up as **"special"**: it adds a stack-up fee and is **not available for economic PCBA**.
- Three signal layers (L1, L3, L6), as the reviewer stated.

## RD-121 Isolation
- **MAINS_ISO keep-out covers all six copper layers.**
- `iso_check.py` on the natively refilled S3 board (fills included, vias checked on every layer):
  - F.Cu, In1, In3, In4, B.Cu: 8.500 mm minimum, set by the pours' own 8.5 mm clearance;
  - In2: 9.094 mm;
  - no non-MAINS copper inside MAINS_ISO;
  - NPTH 9.0 mm.
  - Result: PASS-SCREEN.
- The native DRC MAINS rules are layer-agnostic. They apply to the new layers and report 0 errors on L6, S3 and S9.
- **The independent insulation review has not been done.** It is outside my scope.

## RD-122 Routing order: done as specified
1. **P0 supply (S3):** +5V, +5V_PSU, RLY_5V closed.
   - Native: 0 errors, no +3V3 or GND unconnected.
   - Two inner 0.8 mm power runs on In2 were needed: +5V_PSU (Q8 link and F5/U9 link) and +5V (U8 link).
2. **P0 inhibit/watchdog/relay drive (S9):** PSU_SENSE, PSU_OK, ARM_Q, RLY_INH_A, RLY_INH, EN, GATE2/3, COIL2/3/4 closed.
   - Native: 0 errors; 32 unconnected, all signal nets.
   - Each accepted block was made hard (`NEG_FIXED`) before the next one.
3. **SPI/LAN, then all remaining signals:**
   - negotiated router: 45 → 30 → 26;
   - six-layer Freerouting (`winroute.py --six`): W1 20, W2 14, W4 12, **W6 9**.
   - W6 is not natively verified.
- No plane layer (In1, In3, In4) carries any signal track.
- **USB is NOT to specification yet.** Freerouting put USB at 0.2 mm, partly on In2.
  - A pair-hugging cost (`NEG_HUG`) and the S 0.20 geometry are prepared but have not been run.
  - USB still needs a dedicated pair route on L1 or L6.

## RD-123 Gates (W6)
| Gate | Result |
|---|---|
| Zero unconnected | ✗ **9 open**: CC2, ETH_MISO, ETH_RST (0.15 mm), LAN_MOSI_B, LAN_SCLK_B, RTS ×2, ETH_MOSI, ETH_SCLK |
| Zero electrical DRC errors | S9: native 0. W6: not natively run |
| No dangling tracks/vias | S9: native shows 6 dangling (warnings). W6: not run |
| No isolated copper / planes continuous | S3/S9: native, no +3V3/GND unconnected. W6: not run |
| Fresh netlist parity | pad-net changes 0 vs L6 base. Fresh kicad-cli export not repeated |
| Independent insulation review | not done |

**Remaining blockage (exact):**
- the U18 74LVC125 SPI buffer at (133, 110): pins 2/3/5/6 escape between GND fan-out vias and the +5V/+5V_PSU 0.8 mm runs;
- J5.B5 → R56 (CC2);
- the long U2 ↔ U18 SPI runs (28–32 mm);
- RTS, from Q5 to R60 across the relay-drive area.

## RD-124 Calculations
- **USB (FD solver, R6 code, JLC06161H-7628 L1/L2; L6/L5 is identical):**
  - W 0.30 / S 0.15 → **92.4 Ω**;
  - W 0.36 / S 0.20 → **90.1 Ω**. This is the recommended geometry: it needs no clearance-rule change, because 0.20 mm equals the default clearance.
  - Other points: W 0.32/S 0.15 89.7; W 0.30/S 0.13 89.6.
  - No solder mask modelled, so results are conservative-high.
- **Power** (`evidence/pi6l.txt`):
  - In2 0.8 mm at 0.5 oz carries **0.56 A at ΔT 10 °C** and 0.75 A at ΔT 20 °C (IPC-2221 internal).
  - The +5V In2 run carries the U8 TPS2553 path. With R_ILIM 59 kΩ the limit is about 0.40–0.5 A (TI example: minimum 400.6 mA at 59 kΩ). That leaves **≈12 % margin at ΔT 10 °C**. Recommendation: widen this run to ≥1.2 mm or move it to an outer layer.
  - +5V_PSU on In2 carries 0.26 A: OK.
  - Outer runs carry 2.03 A at ΔT 10 °C.
- **Thermal and mechanical:** not repeated for six layers, beyond the thickness change to 1.5544 mm noted above.

## RD-125 Quotations (JLCPCB instant web quote, 2026-12-18)
Basis: bare PCB, 100 × 85 mm, FR-4 TG135, ENIG, 1 oz / 0.5 oz, impedance ±10 %, no Gerber, USD, excluding shipping, tax and PCBA.

| Qty | 4L JLC04161H-7628 | 6L JLC06161H-7628 | 4L per board | 6L per board | 6L vs 4L |
|---|---|---|---|---|---|
| 5 | 59.73 | 116.81 | 11.95 | 23.36 | +96 % |
| 50 | 138.03 | 181.51 | 2.76 | 3.63 | +32 % |
| 100 | 190.63 | 262.51 | 1.91 | 2.63 | +38 % |
| 500 | 637.43 | 763.01 | 1.27 | 1.53 | +20 % |
| 1000 | 1196.03 | 1388.71 | 1.20 | 1.39 | +16 % |

- 6L includes a $33.08 stack-up fee.
- Via covering:
  - 6L: epoxy filled and capped (6L default).
  - 4L: plugged.
- Lead time:
  - 4L: 3–4 days (5–50 pcs), 7–8 days (100+);
  - 6L: 7–8 days (5–50 pcs), 10–11 days (100+).
- These are instant estimates, not formal quotations. A Gerber upload is needed for a binding quote.

## Defects found and fixed this round
- `neglib`: in three-layer mode the goal test only looked at layers 0–1, so B.Cu-only destinations failed falsely.
- `winroute --six`:
  - six-layer DSN, plane shapes on In3/In4;
  - `--fixed`;
  - `FR_TIMEOUT`;
  - balanced padstack copy.
- `loop.py`: now checkpoints every round. One run was lost before this fix.
- `pw_check`: six-layer plane rules.

## Next steps
1. When the Mac is connected: native refill + DRC of W6, then fresh netlist parity and iso_check.
2. Close the last 9 links. Options:
   - relocate U18's GND fan-out vias, or move U18 / the U9 cluster a few mm (placement change, needs review);
   - give CC2 a B.Cu path behind J5.
3. Route the USB pair at W 0.36 / S 0.20 on L1 or L6 with ≤2 via pairs, and record the measured skew.
4. Widen the In2 +5V run.
5. Independent insulation review.
