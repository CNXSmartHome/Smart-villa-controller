# RD-154 — USB ESD (D20) flow-through trial (EVT-R7, engineering only)

**Result: the trial was REJECTED and the design is unchanged.** The design checkpoint is still `ae51b55` (= `f8b7aa4` copper). The trial board is kept only as evidence (`trial_rejected/V6_D20_flow_through_TRIAL.kicad_pcb`, native DRC `R7-U1-native-drc.rpt`).

## Before (`f8b7aa4` / `ae51b55`)
- **USB-UART:** U3 is a **CH340C**, USB **Full-Speed** (12 Mbit/s).
- **ESD array:** D20 is a USBLC6-2SC6 on B.Cu at (127.13, 106.23). That is 13.1 mm from the J5 USB pads, connected as a **branch (stub)** off the pair:

  | Line | Stub length | Made of |
  |---|---|---|
  | USB_P | **22.1 mm** | In2 tap 7.3 mm + 1 via + B.Cu 14.8 mm |
  | USB_N | **16.0 mm** | B.Cu from the J5 breakout via |

  These are longer than the "≈13 / 20 mm" quoted in RD-141.
- **Signal integrity:** at Full-Speed (edges ≥ 4 ns) a 16–22 mm stub (≈ 0.15 ns) is negligible.
- **ESD:** the stub adds roughly 15–25 nH between the pair and the TVS. During an IEC 61000-4-2 discharge (≈ 30 A, < 1 ns rise) the voltage at the junction can exceed the TVS clamp by several hundred volts, and the junction leads on toward U3. This is an **ESD-robustness risk**, not an SI risk.
- Main pair: In2, W0.16/S0.20 = 90 Ω (unchanged).

## Trial (after)
- **Placement:**
  - D20 was moved on B.Cu to (113.5, 123.0, 0°). This is the only area near J5 where the pair could pass through it; the placement search found 82 positions, all inside the same strip.
  - P went through pads 1 → 6 and N through pads 3 → 4, with **continuous B.Cu copper between the pads**, so the layout does not rely on the internal I/O1/I/O2 connection.
  - VBUS (pin 5) was taken to a via under the package. U0RXD and RS485_RX were re-routed locally to make room.
- **Trial numbers:**
  - Stubs 0 mm.
  - Total pair copper: P 62.5 → 41.2 mm, N 57.0 → 45.2 mm.
  - 4 vias per line instead of 3 / 2.
  - The B.Cu sections through D20 are about 3–4 mm each. They are single-ended microstrip over In4 GND, not the 90 Ω coupled pair; acceptable at Full-Speed.
- **Native DRC on the trial (after refill): 2 errors and 0 unconnected, so the trial was rejected:**
  1. **`items_not_allowed`:** D20 sits inside rule area **`ENCL_BOTTOM_SUPPORTS`** (x 99.5–120.5, y 122.2–125.0, B.Cu, footprints not allowed). This is an **enclosure support rib, a mechanical interface**. The placement search had not included this rule area. **Not allowed under RD-142.**
  2. `starved_thermal` on D20.2 (GND). This could be fixed, but it does not matter after item 1.
  - There was also one dangling VBUS via, which could be fixed.
- **Re-run of the search with the enclosure rule area included:**
  - No legal position for D20 on B.Cu in x 100–120 / y 112–122.2.
  - No legal position on F.Cu in x 100–132 / y 108–124.
  - Placement and the other parts were left as they are.

## Decision needed (escalation)
A flow-through ESD layout near J5 needs one of the following:
- (a) Move other SELV parts out of the J5 area to free about 3.5 × 3.5 mm on B.Cu north of y 122.2. Candidates are R55/R56 (CC), C33 and parts of the USB_EN/Q9 group. This is a local placement change, but it cascades into re-routing CC1/CC2, VBUS and +5V_FIELD. +5V_FIELD is FIELD-class (0.3 mm).
- (b) A mechanical decision to shorten the enclosure support rib under J5. This changes a mechanical interface and needs owner approval.
- (c) Keep the stub and verify ESD at EVT: IEC 61000-4-2 contact/air discharge on the USB-C shell and pins with CH340C operation monitored. This is the cheapest path.

My recommendation is (c) for EVT, plus (a) as a candidate for the next layout revision if the ESD test fails.
