# RD-153 — Ethernet SPI review (EVT-R7, engineering only — analysis, no board change)

Board: RD-152H checkpoint `ae51b55` (copper identical to `f8b7aa4`). Data: `RD153_spi_geometry.txt` (script `spi_geo.py`).

## 1. Facts from the design
- **MCU module:** U2 = **ESP32-WROOM-32UE-N4** (ESP32-D0WD-V3, U.FL connector). The request says "ESP32-S3"; the board uses an **ESP32**, not an S3, so the S3 limits do not apply. (S3 parts appear only in the firmware's `sdkconfig.defaults.esp32s3` for another target.)
- **SPI pins:**

  | Signal | Module pin | GPIO |
  |---|---|---|
  | ETH_SCLK | 8 | IO32 |
  | ETH_MOSI | 9 | IO33 |
  | ETH_MISO | 7 | IO35 (input-only) |
  | ETH_CS | 29 | IO5 |
  | ETH_INT | 4 | IO36 |
  | ETH_RST | 23 | IO15 |

  IO32, IO33 and IO35 are **not** the ESP32 SPI2/SPI3 IO_MUX pins (SPI2: 14/12/13, SPI3: 18/19/23), so the SPI master will route through the **GPIO matrix**.
- **Path:**
  - SCLK, MOSI, CS and RST go ESP32 → U18 74LVC125A buffer → 33 Ω series (R124, R125) → J9 (2×8 header to an external W5500 module).
  - MISO goes J9.7 → U2.7 **directly**: no buffer and no series resistor. R132 (100 k) is a bias resistor on ETH_MISO, not a series part.
- **Firmware:** **there is no SPI clock setting yet.** `components/netmgr/netmgr.c` has `netmgr_eth_bringup()` marked `TODO(net): esp_eth (RMII/SPI PHY) bring-up`. No `clock_speed_hz` and no W5500 driver exist anywhere in `components/`, `main/` or the sdkconfig defaults. The "actual firmware SPI clock" **cannot be read; it is not defined yet**. The limits below should become the firmware requirement.

## 2. Board geometry (native-refilled board)
| Net | Length | Layers | Vias | Reference-plane coverage (±0.5 mm) |
|---|---|---|---|---|
| ETH_SCLK | 31.7 mm | F 23.2 / In2 8.6 | 2 | F→In1 GND 93 %; In2→In1 GND 83 %, In3 +3V3 83 % |
| ETH_MOSI | 41.5 mm | F 17.8 / In2 23.7 | 2 | 86 % / 89 % |
| ETH_MISO | 88.0 mm | F 24.1 / In2 59.5 / B 4.5 | 6 | F 88 %; In2 91 %; **B.Cu over In4 GND only 33 %** |
| LAN_SCLK / LAN_MOSI (after buffer) | 21.8 / 21.3 mm | mostly In2 | 1 each | ≈ 90 % |

- **Return path:**
  - F.Cu ↔ In2 transitions share In1 GND as reference, so no stitching via is needed.
  - The ETH_MISO F/In2 ↔ B.Cu transitions move the return from In1 to In4. Both are GND, but the nearest GND stitching via is 1.9 mm to **10.3 mm** away (via at 144.93, 101.97).
  - The 4.5 mm B.Cu section has poor In4 coverage (33 %): In4 has openings there.
- **Propagation delay of the board traces:** about 6.1 ps/mm on F/B microstrip and 6.8 ps/mm on In2 stripline.
  - SCLK ≈ 0.20 ns; LAN_SCLK ≈ 0.15 ns.
  - MISO 88 mm ≈ **0.60 ns**.

## 3. Timing budget (full-duplex read, SPI mode 0)
ESP-IDF limit for the ESP32 SPI master: **f_max = 80 / (floor(t_MISO / 12.5) + 1) MHz**. The GPIO matrix adds 2 APB cycles (25 ns) to t_MISO. Its typical limit is **26.67 MHz** with 0 ns slave delay. The datasheet values below are worst case unless marked.

| Component of t_MISO | ns |
|---|---|
| SCLK trace ESP32 → U18 | 0.2 |
| 74LVC125A t_pd (3.0–3.6 V, −40…85 °C, max) | 4.8 |
| LAN_SCLK trace + 33 Ω/load RC (estimate) | 0.5 |
| J9 + cable + module traces to W5500 (unknown; estimate for ≤ 10 cm) | 1.0 |
| W5500 t_OV (output valid) | 5.0 |
| MISO module + cable + J9 (estimate) | 1.0 |
| MISO board trace 88 mm | 0.6 |
| **Slave-side total** | **≈ 13.1** |
| + GPIO matrix (2 × 12.5) | 25 |
| **t_MISO** | **≈ 38.1** → floor(38.1 / 12.5) = 3 → **f_max ≈ 20 MHz** |

- The 88 mm MISO trace adds only 0.6 ns. It is **not** what limits speed. The limits are the GPIO matrix (25 ns), the 74LVC125A on SCLK (4.8 ns) and the W5500 t_OV.
- Without the cable and module estimates, t_MISO is about 36 ns, still 20 MHz. Reaching 26.67 MHz needs t_MISO < 37.5 ns, with almost no margin.
- **Consistent with the earlier routing intent:** the R6 M4 milestone (`docs/svc100_din_evt_r6/ROUTING-MILESTONES-R6.csv`) already said "SPI <= 20 MHz (start 8 MHz)".
- **Recommendation for firmware (owner decision):**
  - `clock_speed_hz ≤ 20 MHz` for full-duplex W5500 reads with this pin assignment.
  - Start bring-up at 10–16 MHz.
  - A 20 MHz clock (≈ 2.5 MB/s raw) is adequate for the W5500's practical 10–15 Mbit/s TCP throughput.
  - Higher clock speeds need the IO_MUX pins (IO18/19/23 + IO5), which is a **schematic change → escalation**, or half-duplex reads with dummy cycles in firmware.
- **Signal integrity of MISO (open point):**
  - MISO has no source termination at the W5500 end and crosses about 88 mm of board plus the header and cable.
  - At ≤ 20 MHz with W5500 edges, ringing is likely tolerable but has not been verified.
  - Proposal for EVT bench measurement: probe at U2.7 with the real module and cable.
  - A footprint for a 22–33 Ω series resistor near J9.7 would be a schematic change → escalation.

## 4. Routing under the ESP32 module (U2 = WROOM-32UE)
- **Under the module body (pad rows x 101.6–118.4, y 90.5–109.4):**
  - ETH_SCLK: F 12.3 mm, In2 9.0 mm, vias at (110.40, 103.13) and (117.05, 107.33).
  - ETH_MOSI: F 13.8 mm.
  - ETH_MISO: In2 10.7 mm, via at (101.95, 98.26) next to pin 7.
  - F1 already had 116 F.Cu segments of other nets under the module.
- **Module guidelines:**
  - The WROOM-32UE has **no PCB antenna and no antenna keep-out**. Its U.FL connector is on the module itself.
  - Espressif's "keep all layers clear under the IPEX connector" rule applies to a connector on the base board; there is none here (see RD-155).
  - The remaining requirement is mechanical and electrical isolation from the module underside: all vias are tented on both sides (board default `tenting front yes / back yes`), and F.Cu tracks are under solder mask.
  - The module's GND pads (the 3×3 EPAD grid) keep their DRC clearances (0 errors).
- **Residual risk (reviewer):** F.Cu SPI tracks under the module can couple to the module's internal 40 MHz crystal and flash lines through the module PCB. Espressif gives no hard rule against routing under the module, but best practice keeps a solid GND under the module on L1. This is a design-review judgement and needs no change to pass DRC.
