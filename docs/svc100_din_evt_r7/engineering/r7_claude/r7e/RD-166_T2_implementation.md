# RD-166 — T2 implementation: LAN expansion connector 2×8, pitch 1.27 mm

Branch `hardware/svc100-din-evt-r7e-claude` (from R7D `d16aca6`). R7D checkpoints untouched. Canonical, SVC-200 and RoomBus untouched.
**Status: CAD screening only.** Nothing below is a physical test result or an independent safety approval.

## 1. What changed

| Item | R7D | R7E |
|---|---|---|
| Main J9 | 2×8 2.54 mm box header (141.0, 93.0) | Amphenol Minitek127 **20021511-00016T4LF**, 2×8 1.27 mm, shrouded THT, centre-slot key, at (146.6, 92.4) rot 0 |
| Adapter J1 | 2×8 2.54 mm IDC header, adapter 100…132 × 100…127.8 | Same Amphenol part, **B side**, between the J2/J3 module socket columns, pin 1 (110.955, 115.565); board cut to 100…132 × 100…119.2 (adapter underside at enclosure z ≈ 34) |
| Cable | 16-way 1.27 mm IDC ribbon | 16-way 0.635 mm-pitch IDC ribbon, IDC socket family Amphenol 20021444 (16 way, polarised) — **exact P/N to be confirmed against the Amphenol mating chart** |
| Footprint | — | `svc_din:Header_2x08_P1.27mm_Shrouded_Vertical_Amphenol_20021511-00016T4LF` (generated, both projects' `svc_din.pretty`). Pad 1.0 mm / drill 0.65 mm is **PROVISIONAL** until checked against the Amphenol PCB layout drawing (RD-171 item) |

MAINS copper: **not touched** (see §5).

## 2. Pin map (unchanged logical map R4b; both ends identical numbering)

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | LAN_3V3 | 2 | GND |
| 3 | LAN_SCLK | 4 | GND |
| 5 | LAN_MOSI | 6 | GND |
| 7 | ETH_MISO | 8 | GND |
| 9 | LAN_CS | 10 | GND |
| 11 | ETH_INT | 12 | LAN_RST |
| 13 | LAN_3V3 | 14 | GND |
| 15 | NC | 16 | NC |

In a flat ribbon conductors run 1,2,3…16, so SCLK, MOSI, MISO and CS are each flanked by GND conductors. Adapter side: J1 → J2 (WIZ850io J1 row: GND, GND, MOSI, SCLK, CS, INT) and J3 (GND, 3V3, 3V3, NC, RST, MISO). Fresh schematic netlist export vs PCB: 0 mismatches on both boards.

## 3. Routing

- Main board: 16 pads re-routed (SELV only) — LAN_3V3 0.4 mm F / 0.3 mm B, signals 0.2 mm, 7 new 0.6/0.3 vias, GND pads to zone planes. Old 2.54 mm stubs removed. Changed copper limited to nets ETH_INT, ETH_MISO, GND, LAN_3V3, LAN_CS, LAN_MOSI, LAN_RST, LAN_SCLK; only footprint moved is J9.
- Adapter: 2-layer, signals 0.2 mm, LAN_3V3 0.3 mm (two paths: pin 1 → C2/C1 → J3.2/J3.3 on F, pin 13 tie on B), GND zones both layers.

## 4. Electrical screening (calculations, not measurements)

| Check | Basis | Result |
|---|---|---|
| Current rating | Minitek127 1 A/contact (Amphenol); LAN_3V3 on 2 contacts; WIZ850io/W5500 supply ≈ 132 mA typ, ≤ 200 mA design value | 0.1 A/contact; even with one contact open 0.2 A ≤ 1 A → margin ≥ 5× |
| Voltage drop | ~65 mm ribbon, AWG30 ≈ 0.34 Ω/m: 3V3 2 conductors ≈ 11 mΩ, GND 6 conductors ≈ 4 mΩ. Contact resistance **50 mΩ per contact** (distributor data for the 20021444 IDC receptacle; header-side value to confirm), 2 mating interfaces: 3V3 2 × 25 mΩ, GND 2 × 8.3 mΩ | ≈ 82 mΩ total loop → ≈ 16 mV at 200 mA (≈ 0.5 % of 3.3 V). PCB traces add < 2 mV. *(R7E rev: the first RD-166 issue assumed 20 mΩ per contact → 8.4 mV)* |
| SPI SI | 33 Ω series R124/R125 on SCLK/MOSI at source; 74LVC125 (IOFF) buffer U18; signal/GND interleave in ribbon; total path ≈ 67 mm cable + < 40 mm PCB | Electrically short for 10 MHz default / 20 MHz ceiling. **Ringing/overshoot must be measured on EVT (scope at WIZ850io pins)** — not claimed as PASS |
| Pin mapping | Netlist parity, both PCBs | 0 mismatches |
| Keying | Shroud centre slot + polarised IDC socket; pin-1 marks on silk/fab both boards | Reverse insertion mechanically blocked **if** the socket P/N has the polarisation key — confirm on sample |
| Retention | Friction only (no latch on this header) | Not sufficient alone for a DIN unit under vibration → retention feature in cover/bracket proposed in RD-167 |
| Back-power | U17 TPS22918 switches LAN_3V3; U18 has IOFF | No change from R7D |

## 5. Native checks (KiCad 10.0.4 via MCP, files as saved on the Mac)

| Check | Main board | Adapter |
|---|---|---|
| Native DRC errors | **0** | **0** |
| DRC warnings | 129, all `lib_footprint_mismatch` (same set as R7D; new J9 not flagged; analysed in RD-171) | **0** |
| ERC | 0 errors / 0 warnings | 0 errors / 0 warnings |
| Unconnected (union-find incl. zone fills) | 0 (110 nets) | 0 (8 nets) |
| Fresh netlist parity | 0 mismatches (542 sch nodes; only H1–H3 PCB-only) | 0 mismatches |
| MAINS identity vs R7D 508c0e4a | identical (0.0 mm² symmetric difference on all 6 Cu layers) | n/a |
| MAINS identity vs f8b7aa4 | identical | n/a |
| MAINS vs R3 (e376d57) | identical on F.Cu/In1/In2/B.Cu; In3/In4 = THT pad rings of the later 6-layer stack (77.32 mm² each, equal to In1/In2); no MAINS footprint moved | n/a |
| iso_check | MAINS ↔ non-MAINS copper ≥ 8.500 mm all layers; NPTH ≥ 9.007 mm → PASS-SCREEN | SELV only |

Board SHA-256: main `f63d9598…0e1851`, adapter `18ce8beb…5fde8b` (full values in SHA256.txt).

## 6. Wi-Fi only vs Wi-Fi + LAN (one main PCB)

| Variant | Main PCB fitted | Not fitted (DNP) | Extra parts |
|---|---|---|---|
| WIFI | everything except LAN group | J9, U17, U18, C61, C62, C63, R122, R124, R125, R126, R127, R132 (proposal; R121/R123 stay as U2-side defaults) | none; firmware Ethernet disabled |
| LAN | all | — | adapter PCB + J1, WIZ850io, 16-way 1.27 mm IDC cable, LAN bracket |

The DNP property is not yet set per variant in the schematic (KiCad variants/BOM split are done in RD-171).

## 7. Open items

1. Confirm 20021511-00016T4LF pad/drill from the Amphenol layout drawing (provisional 1.0/0.65).
2. Confirm IDC socket P/N, polarisation and contact resistance.
3. Measure SPI waveforms and supply drop on EVT hardware.
4. Retention clip (RD-167).
