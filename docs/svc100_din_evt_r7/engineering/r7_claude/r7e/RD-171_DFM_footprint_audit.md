# RD-171 — DFM and footprint audit; BOM and cost by variant

**Rule followed:**
- No warning was suppressed.
- No DRC rule, severity or exclusion was changed.
- "Update footprints from library" was **not** used.

## 1. The 129 `lib_footprint_mismatch` warnings: cause found and fixed

**Method:** `scripts/fpcmp.py` compares every flagged board footprint with its `svc_din.pretty` copy, pad by pad and graphic by graphic. It checks number, type, shape, size, drill, local position, relative angle, layers, mask, paste, zone connection and rounding ratio, plus graphics, 3D model, attributes and user text. For bottom-side parts it tests two storage conventions:
- KiCad's own flip (local Y mirrored);
- an X-mirror (KiCad's flip plus 180°).

**Library copies:** 48 of the 51 `svc_din.pretty` files are **byte-identical** (UUIDs and generator stamps aside) to the KiCad 10 official library on this Mac. The exceptions are the project-modified MKDS terminal footprint and two project footprints (Schurter UMT-H, Amphenol 20021511).

### Finding (before the fix, board `11196e73…`)

| Count | Footprints | Cause | Effect |
|---|---|---|---|
| 123 | **all** bottom-side footprints (R, C, D, TP, SOT, SMDIP, BT1, …) | stored X-mirrored instead of KiCad's flip convention. The absolute copper is right (parity 0, DRC 0 errors), but the local frame is the library rotated by 180° | KiCad flags them. **Hazard:** "Update footprint from library" would rotate every asymmetric bottom part by 180° about its origin and break its routing |
| 3 | H1–H3 mounting holes | attribute `board_only` added, courtyard on both sides, reference text removed (earlier rounds) | intentional; no copper |
| 2 | J2, J3 (Phoenix PT) | pin-1 silk triangle moved 0.8 mm (silk only) | intentional; no copper |
| 1 | J1 (Phoenix MKDS, **MAINS**) | pad 1 oval: library copy carries a `roundrect_rratio` that the board copy lacks. The ratio has no effect on an oval pad | no copper effect; **not touched** (MAINS) |

The R7D note "3D model reference removed (C62 …)" and "J5 shell zone_connect" are **not** among the flagged items on this board: KiCad does not flag them. R56 pad 2 `zone_connect solid` (RD-140 starved-thermal fix) is also not flagged.

### Fix (`scripts/flipfix.py`)

For each of the 123 bottom-side footprints, none of which carries a MAINS net:
- footprint rotation + 180°;
- every local coordinate point-reflected;
- pad angles + 180° (all pads are 180°-symmetric: roundrect, rect or circle).

This is the same absolute geometry written in KiCad's convention.

**Proof that nothing physical moved:**

| Check | Result |
|---|---|
| Every pad polygon before vs after (549 pads) | max symmetric difference 1.6e-14 mm² |
| Pad nets and layers | identical |
| All footprint graphics, absolute coordinates (1,911 items) | 0 differences |
| fpcmp after the fix | 123 bottom parts match the library in KiCad's frame, no other difference |
| **Native DRC (KiCad 10.0.4)** | **0 errors; warnings 129 → 6** (the 6 above: J1, J2, J3, H1–H3) |
| Connectivity / parity / MAINS identity / iso_check | 0 / 0 mismatches / identical to R7D and f8b7aa4 / PASS-SCREEN (≥ 8.500 mm) |

Side effect: 3D models of bottom parts are now oriented like their pads. Before the fix they were 180° off for asymmetric parts in the KiCad 3D view and STEP export.

## 2. Land patterns against manufacturer data

| Footprint (qty) | Key pad data (library) | Manufacturer data | Status |
|---|---|---|---|
| Relay_SPST_Omron_G5NB (K1–K4) | 4 THT, pad 1.8, drill 1.1 | Omron G5NB-EL drawing: "Four, 1.1 dia." holes | **matches** |
| TerminalBlock MKDS-1,5-9-5.08 (J1, MAINS) | 9 THT oval 1.7 × 3.0, drill 1.3 (project-modified from KiCad's Ø2.6 round) | drill 1.3 mm per KiCad generator data for Phoenix MKDS 1,5 | drill consistent. **DFM note:** annular ring 0.20 mm across the narrow axis. Fabricable (IPC class 2 ≥ 0.05 mm), but weak for a screw terminal under torque. MAINS pad: change needs MAINS review |
| TerminalBlock PT-1,5 (J2, J3) | THT 2.4, drill 1.2 | KiCad official (Phoenix generator) | stock; drawing check open |
| RV_Disc_D15.5 P7.5 (RV1 TMOV14RP300E, MAINS) | THT 1.8, **drill 0.8** | lead diameter of TMOV14RP not retrieved | **OPEN, high priority:** a 0.8 mm finished hole is generic KiCad; if the TMOV lead is ≥ 0.8 mm it will not insert. Check the Littelfuse drawing. MAINS pad: change needs review |
| Converter IRM-10 (PS1, MAINS) | THT 3.0, drill 1.5 | KiCad official footprint for IRM-10 | stock |
| Fuse_Schurter_UMT-H (F1, F2, MAINS) | 2 SMD rect 3.75 × 5.6 (project footprint) | Schurter 3403 land pattern not retrieved | **OPEN** |
| Header 2×08 1.27 Amphenol 20021511 (J9, adapter J1) | THT pad 1.0, drill 0.65 (provisional) | Amphenol drawing 20021511 Rev D exists but its values are in an image; not read | **OPEN:** a 0.4 mm square post (0.57 mm diagonal) leaves only 0.08 mm in a 0.65 mm hole. 0.70 mm is preferable if the drawing allows (pad 1.0 → ring 0.15 mm) |
| SMDIP-4_W9.53 (U11–U15 LTV-817S-TA1) | SMD 2.0 × 1.78, row 9.53 | KiCad official (IPC-7351); Lite-On "S" lead form | stock; drawing check open |
| SW_SPST_B3U-1000P (SW1) | SMD 0.9 × 1.7 | KiCad official, Omron-specific | stock |
| BatteryHolder_Keystone_3000 (BT1, DNP) | 2 × 3.5 × 3.3 + Ø10.2 contact | KiCad official, Keystone-specific | stock |
| USB4105 (J5) | per KiCad official GCT footprint | KiCad official | stock |
| ESP32-WROOM-32UE (U2) | 38 + 9 + GND pad + 12 thermal vias Ø0.2 | KiCad official | stock; the 0.2 mm vias need the fab's minimum drill (check) |
| Chip R/C/D, SOT-23, SOT-23-6, TSSOP, SOIC, SMA, SOD | IPC-7351B nominal (KiCad generator) | generic JEDEC/EIA packages | stock |

**Paste, mask and courtyard:**
- Pads inherit the board defaults; no footprint overrides mask or paste except where the stock library does.
- Courtyards are the stock courtyards; for H1–H3 the courtyard was moved to both sides on purpose.
- Pin mapping: netlist parity 0 mismatches on both boards.
- Rotation of bottom parts is now in KiCad's convention, which makes the position file consistent with the library origin.

## 3. BOM by variant

Files:
- `evidence/R7E_BOM_WIFI.csv`: 184 parts fitted.
- `evidence/R7E_BOM_LAN.csv`: 204 parts fitted, including the adapter and the LAN kit.

Both variants use the same main PCB. Wi-Fi-only leaves J9, U17, U18, C61–C63, R122, R124–R127 and R132 unfitted (proposal, RD-166 §6). The RTC parts BT1, U5 and C25, and D39, are DNP in both.

| LAN-only item | Qty | Indicative unit price (US$) | Source |
|---|---|---|---|
| WIZnet WIZ850io | 1 | ≈ 18–23 | TME list price |
| Amphenol 20021511-00016T4LF header (J9 + adapter J1) | 2 | ≈ 1.25 at 100 pcs | DigiKey list price |
| Amphenol 20021444-00016T4LF IDC socket (P/N to confirm) | 2 | ≈ 3.8–4.7 | distributor list prices |
| 16-way 0.635 mm ribbon, ~70 mm | 1 | ≈ 0.2 (estimate) | estimate |
| Adapter PCB 32 × 19.2 mm, 2 layers | 1 | ≈ 1–2 (estimate) | estimate |
| Adapter J2/J3 sockets (Wurth 61300611821), C1, C2 | 4 | ≈ 1.2 total (estimate) | estimate |
| Main-PCB LAN group (TPS22918, 74LVC125, 7 R, 3 C) | 1 set | ≈ 0.7 (estimate) | estimate |
| LAN bracket (moulded in production) | 1 | tooling-dependent | — |
| **LAN delta** | | **≈ US$ 31–38** per unit | indicative only, not a quotation |

The IDC sockets are a large share of the LAN delta. A board-to-board stack (Minitek127 receptacle 20021311 on the adapter) would remove the cable, but it changes the T2 geometry and so is not done in R7E.

## 4. Open items
1. TMOV14RP lead diameter vs 0.8 mm drill (MAINS, needs review).
2. Schurter 3403 land pattern (MAINS).
3. Amphenol 20021511 hole/pad from the official drawing; IDC socket P/N and polarisation.
4. MKDS narrow annular ring (MAINS, review).
5. Fab capability for the 0.2 mm ESP32 thermal vias.
