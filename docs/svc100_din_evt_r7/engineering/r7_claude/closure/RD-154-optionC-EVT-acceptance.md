# RD-154: USB ESD option C, conditional acceptance for EVT only

**Decision (owner, EVT-R7 closure item 3):** option C is accepted **for EVT builds only**. D20 (USBLC6-2SC6) stays where it is, with the current stub routing.

**Not accepted for:** DVT or PVT, or as a production design.

**Fallback rule:** if the ESD validation below fails, option A is implemented in the next layout revision. In option A, D20 moves next to J5 and the D+/D− lines are routed flow-through.

## Layout limitation (as built, board `a3885905…`)
- D20 is not placed between J5 and U3 (CH340C). It is connected through stubs:
  - D+ stub ≈ 22.1 mm
  - D− stub ≈ 16.0 mm
- **Estimated stub inductance:** roughly 15–25 nH. This uses about 0.7–1 nH/mm for a 0.2 mm trace over a plane. It is an estimate and has not been measured.
- During a fast ESD edge (about 0.8 ns rise time), the stub inductance adds an L·di/dt voltage. That voltage reaches U3 before D20 clamps it, so the residual stress on U3 is higher than with a flow-through layout.
- The RD-154 flow-through trial (D20 next to J5) was rejected because the D20 footprint falls in the `ENCL_BOTTOM_SUPPORTS` keepout. Option A therefore needs a change to the keepout or the enclosure support. That is a mechanical change and is not authorised now.
- J5 shell connection, VBUS and GND are unchanged from `f8b7aa4`.

## IEC 61000-4-2 test plan (EVT)
- **Precondition:** this test runs only after the safety-critical circuits have been independently reviewed and physical energisation has been authorised. **Not authorised at present.**
- **Supply for the ESD test:** SELV only, using USB bus power or a bench 5 V supply into the 5V input. 230 VAC stays NO-GO.

| Item | Setting |
|---|---|
| Generator | IEC 61000-4-2 compliant (150 pF / 330 Ω), calibrated |
| Setup | Table-top setup per IEC 61000-4-2 §7.1.1: HCP/VCP, 470 kΩ bleed straps, EUT on 0.5 mm insulation |
| EUT config | SVC-100 DIN in the EVT-R7 enclosure, USB cable (1 m) to a host PC running a serial loopback/log at 115200 baud via CH340C. Firmware logs a heartbeat every 1 s. |
| Contact discharge | ±2 kV, ±4 kV (level 2), then ±6 kV (level 3, informative), 10 discharges per polarity per point, ≥1 s apart |
| Air discharge | ±2, ±4, ±8 kV, 10 per polarity per point |
| Contact points | USB connector shell (J5); enclosure screw/DIN clip if conductive; SMA bulkhead (antenna) |
| Air points | USB receptacle opening; enclosure seams near J5; label/HMI window |
| Indirect | HCP/VCP at ±4 kV contact |
| Monitored | USB enumeration (CH340C VID/PID present), serial heartbeat, ESP32 reset count, relay states (outputs must not change), RS-485 frame errors |

**Pass criteria**
- **Criterion B** (EN 61000-6-1 / EN 55035 style) at level 2: a temporary loss of the USB link with self-recovery within 5 s, or re-enumeration without user action, is allowed. It is **not** allowed to:
  - reset the ESP32 if the reset changes outputs;
  - cause any relay chatter or relay state change;
  - leave a permanent failure;
  - lose configuration.
- After the test:
  - D+ and D− leakage to GND (curve-trace) must be unchanged within 10 % compared with before the test.
  - CH340C must still enumerate.
  - The full functional test must pass.

**Fail → action:** any criterion missed at level 2, or permanent damage at any level → **implement option A**, and re-test on the new revision.

**Documentation:** test report with photos of the setup, discharge log, monitored-signal log, and the before/after leakage table.

## MISO series resistor (closure item 5)
- **No series resistor is added on ETH SPI MISO** (W5500 → 74LVC125A U18 → ESP32 GPIO35) in EVT-R7.
- Reason: there is no signal-integrity evidence yet (no measured ringing or overshoot and no simulation), and the change would need an independent schematic review.
- The SPI clock is limited in firmware instead (default 10 MHz, hard ceiling 20 MHz, commit `3f1c2bc`). This keeps edge timing margin without a hardware change.
- **Re-open condition:** during EVT bring-up, measure MISO at the ESP32 pin with ≥1 GHz bandwidth and a short ground spring:
  - overshoot or undershoot > 0.5 V beyond the rails, or
  - non-monotonic edges at the sample point at 10 or 20 MHz
  
  → propose a 22–33 Ω source resistor near U18 pin 3, for schematic review.
