# RD-136: routing method deviation, closure evidence (EVT-R7C C6)

**Deviation:** in RD-140..150, connections were routed by a script instead of KiCad's interactive push-and-shove and differential-pair routers:
- a scripted A* search that does not cross other-net copper;
- hand-entered coordinates for some connections;
- string-pulling to straighten the paths.

The result is free-angle traces. This closure shows, from the board file itself, what that method produced and whether it creates any electrical, manufacturing or safety defect.

**Board:** R7C `508c0e4a…`. RD-136 copper is unchanged since `f8b7aa4`, except for the removal of one redundant LAN_3V3 segment (below).

## 1. Scope: what the method actually touched
Comparison with `S6_3313_cleanup` (7db4692), the last board before scripted routing. Evidence: `R7C_rd136_scope_attribution.txt`.

- **249 segments in 21 nets.** By net: USB_P 32, USB_N 28, ETH_MOSI 25, PSU_OK 23, RTS 23, PSU_SENSE 22, PLS_N 20, ETH_RST 13, ETH_MISO 13, USB_EN 12, ETH_SCLK 11, +5V 9, LAN_SCLK_B/CC2/LAN_MOSI_B 3 each, ETH_INT/BTN_SET/RS485_RX 2 each, +3V3/LAN_3V3/GND 1 each.
- **MAINS nets in scope: none.**
- **Safety nets in scope (RLY_INH*, ARM_Q, COIL*): none.**
- Widths in scope: 0.16 mm (41, USB 90 Ω pair), 0.20 (196), 0.30 (2), 0.40 (1), 1.2 mm (9, +5V on In2). None is below its net-class width.

## 2. Geometry audit (`R7C_rd136_geometry.json`)

| Check | RD-136 scope | Whole board | Assessment |
|---|---|---|---|
| Free-angle segments (not 0/45/90/135°) | 103 | 358 (259 existed before RD-136, from earlier imported routing) | Gerber and fabrication handle any angle; no rule requires 45°. Cosmetic / review-readability only. |
| Acute junctions < 90° | **0** after R7C. The only one in scope was a 0° overlap on LAN_3V3, a redundant 0.497 mm segment lying inside a 2.003 mm segment; **removed in R7C**. Copper area identical on all layers, symmetric difference 0.000000 mm² (`R7C_LAN_3V3_copper_identity.txt`). | 5 outside scope: RLY_5V 45°, VBUS 45°, DI2_C 50°, AC_N 66°, GND 70° | All ≥ 45° (no acid-trap geometry below 45°). AC_N is MAINS and not touched (no-change rule). |
| Segments < 0.1 mm (staircase) | 1 (ETH_RST, 0.10 mm) | 630, pre-existing (729 before RD-140) on EN, COIL2/3, RLY_INH_A, ARM_Q, GND, +5V… | RD-136 removed the staircase it had created. The remaining short segments are outside RD-136 and on safety nets (relay inhibit / watchdog), which may not be changed without a dedicated review. They are electrically continuous copper with no DRC finding. Recommend a native "cleanup tracks" under a separate review. |
| Dangling / unconnected / isolated copper | 0 / 0 / 0 | 0 | Native DRC |
| Clearance and width rules | 0 violations | 0 | Native DRC (R7C run: 0 errors, 129 lib_footprint_mismatch warnings only) |
| Netlist parity | PASS | PASS | `R7C_parity_vs_r7_schematic.txt` |

## 3. Electrical consequences of the method

| Topic | Evidence | Assessment |
|---|---|---|
| **Long routes** | ETH_MISO 88.0 mm (In2 59.5, F 24.1, B 4.5, 6 vias); ETH_MOSI 41.5; ETH_SCLK 31.7; PLS_N 52.2; RTS 51.0 | **SPI:** extra flight time SCLK + MISO ≈ 120 mm × ~6.9 ps/mm ≈ **0.83 ns**, small next to the 25 ns half-period at the 20 MHz firmware ceiling (`3f1c2bc`; default 10 MHz). With 74LVC125A edges (~1–2 ns), MISO is electrically long, so ringing is possible. That is the open MISO-resistor question, with measurement criteria in RD-154/closure item 5. **PLS_N / RTS:** low-frequency (pulse input, auto-reset), so length is not critical. |
| **USB pair** (scripted, not KiCad diff-pair router) | USB_P 62.5 mm, USB_N 57.0 mm (skew 5.5 mm ≈ 38 ps); W 0.16 / S 0.20, ~90 Ω (RD-133) | CH340C is USB **full-speed** (12 Mb/s, rise time 4–20 ns): 38 ps skew is negligible. Acceptable. |
| **ETH_SCLK / ETH_MOSI on F.Cu under the ESP32 module** | 2.5 / 2.4 mm² of copper under the module body; nearest other-net module pad 0.204 mm (U2.25 IO0) / 0.235 mm (U2.15 GND), both ≥ the DRC minimum | Covered by solder mask; the module underside has only edge pads and the GND pad. IO0 is a strapping pin, sampled while ESP32 is in reset, when SCLK is idle. Accept with assembly inspection: X-ray of the U2 GND pad / under-module shorts at EVT build. |
| **Vias** | Scripted via placement uses the RD-150 neglib via-radius penalty | Vias obey hole/annular/clearance rules (DRC 0). |

## 4. Disposition
- **RD-136 status: CLOSED with evidence.** The routing method left no geometric, DRC, parity or safety-net defect. Its measurable consequences (free angles, long SPI routes, traces under U2) are bounded above, and the SPI length is covered by the firmware clock ceiling and the MISO measurement criteria.
- Reviewer sign-off on this closure is requested. The closure does not change any PASS/NO-GO status.
- **Carried forward, outside RD-136:**
  - 630 pre-existing short segments on safety and other nets → cleanup only under a dedicated review;
  - MISO signal integrity → measure at EVT bring-up (needs energisation approval).
