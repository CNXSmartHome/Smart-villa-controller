# RD-191 — HMI Relay Safety (R7H, Claude)

Status: **CANDIDATE ONLY — not merged into the R7G baseline.** Needs approval from the user and Codex because it changes the J6 hardware interface.
Baseline: `hardware/kicad/rd140_claude/svc100_din_main_evt.kicad_pcb`, sha256 `117a9748…f38c`. The baseline was not changed.
Scope: SELV / 3.3 V logic only. The MAINS copper, relay inhibit, watchdog/keep-alive and buck were not changed.

## 1. What the current design does (from the schematic and the board copper)

| Item | Where it is |
|---|---|
| Relay drive | U2 GPIO23/19/18/4 → net `RLYx_CTRL` → R10/R20/R30/R40 100 Ω → AO3400A gate, with 4.7 kΩ pull-down (R11/R21/R31/R41) |
| HMI branch | The **same net `RLYx_CTRL`** (GPIO side of the 100 Ω) also goes to J6 pins 7–10 and on through the ribbon cable to the HMI board: `H_Rx` → 1 kΩ (R14x) → amber LED → GND |
| J6 pin order | 1 +3V3, 2 SDA, 3 SCL, 4 BTN_SET, 5 LED_STAT, 6 GND, **7 RLY1, 8 RLY2, 9 RLY3, 10 RLY4** |
| Board topology | RLY1/RLY2 branches end at J6. **RLY3 and RLY4 route _through_ the J6 pads** (J6.9 and J6.10 sit mid-path on the board), so the gate copper currently depends on the connector pads |

Consequence: the relay gate nets go off the main board onto a flexible cable that sits next to each other and next to +3V3/GND. Nothing on the main board separates the gate from what happens on the cable or on the HMI board.

## 2. Single-fault analysis and simulation

Model: `evidence/rd191_fault_sim.py`, which is a DC nodal solve. Results are in `rd191_fault_sim.txt` / `.json`.
- The ESP32 output is modelled as an ideal source plus 30 Ω.
- AO3400A Vgs(th) is taken over its datasheet range, 0.65–1.45 V.
- The cable fault is modelled as 0.05 Ω.
- This is a calculation, **not a bench measurement**.

| Fault (one at a time) | Current design | A: 1 k series on the J6 branch | B: buffer on the J6 branch | C: J6.7–10 disconnected (this candidate) |
|---|---|---|---|---|
| Adjacent conductors shorted (R1–R2, R2–R3, R3–R4), one channel commanded ON and the other OFF | Gate of the **OFF** channel ≈ **1.60 V** (above the max Vth) → **unintended relay ON likely**. GPIO current ≈ **55 mA** | OFF gate 0.00 V, 1.6 mA | OFF gate 0.00 V | Not coupled |
| Cable conductor shorted to +3V3 (crushed cable, HMI board fault) | OFF gate **3.23 V** → **relay ON**. GPIO sinks ≈ **110 mA** | OFF gate ≈ 0 V, 3.3 mA | 0 V | Not coupled |
| Shorted to GND (J6.6 is next to J6.7) | Commanded relay cannot turn ON (fail-safe direction). GPIO ≈ 110 mA | OK | OK | Not coupled |
| Series part fails short | — | Falls back to the current design. A second fault is needed before a hazard appears | Buffer failure → depends on the failure mode | No added parts |
| Result count | **3 cases of unintended ON, 6 cases of GPIO overcurrent** | 0 / 0 | 0 / 0 | 0 / 0 |

Key point: the keep-alive (RLY_ARM → 74LVC1G123 → RLY_INH → Q8 → RLY_5V) **does not prevent H1**. While the firmware is running and arming normally, the coil supply is present, so a gate pulled up by the cable energizes the relay.
The ESP32 GPIO absolute maximum is in the tens of mA. The 55–110 mA in the current design is also a risk of damaging the GPIO, which can then fail to an unknown state.

## 3. Comparison of the options

| | A: 1 kΩ series (main board) | B: buffer 74LVC (main board) | **C: disconnect J6.7–10 (candidate)** |
|---|---|---|---|
| Protects against H1 | Yes | Yes | Yes (structurally, no coupling path at all) |
| H2 (LED shows the gate, not the coil) | Unchanged | Unchanged | No longer applies |
| Parts added | 4 × 0402/0603 | 1 IC + decoupling | **None** |
| Layout | **Not feasible in the current layout.** See §4 | Same as A, and harder | Copper removal plus short RLY3/RLY4 reconnects. DRC passes |
| Firmware | None | None | None needed for safety. If the relay LEDs come back through an I2C expander on the HMI board (SDA/SCL already on J6.2/3), Codex must add a driver |
| Downside | The LED is dimmer (≈0.7 mA). Needs a local re-layout of the J6 area | Extra cost and power | **The 4 amber relay LEDs on the HMI stay dark** until the HMI board gets an I2C expander (e.g. TCA9534/PCA9554 at 3.3 V) |

## 4. Layout feasibility (honest result)

- An inline 0603/0402 resistor will not fit on any existing J6 branch segment. The J6 area is too dense (0.8 mm gap between pads, In2/B fully used).
- Grid autorouting (0.05 mm, clearance 0.2 mm) with free placement **can** close the routing for HMI_R4 / RLY4. The result is a stub of **18–22 mm** on the gate net (RLY4_CTRL) and on HMI_R4. I **rejected it on quality grounds**: a long stub on a gate net in a dense area adds coupling and EMI.
- Option A or B therefore needs a deliberate re-layout of the J6 area. Examples: move J6, or place a 4-resistor array directly behind J6 on B.Cu and rearrange a few vias. That should be done by a person or a layout review. It cannot be closed by automated patching.

## 5. Candidate C — what was actually done

Folder: `hardware/kicad/candidates/R7H_RD191_optC_HMI_I2C/` (a full project copy, with schematic, for ERC).

PCB:
- Removed the J6 branch: 30 segments + 2 vias on RLY1–4_CTRL.
- Set J6 pads 7–10 to no net.
- Reconnected the RLY3 path that used to pass through J6.9: 25 F.Cu segments, ≈5.2 mm, no vias.
- Reconnected the RLY4 path that used to pass through J6.10: 12 segments + 1 via, ≈2.1 mm.
- Removed 2 dangling stubs left over from the old branch.

Schematic `sheets/03_MCU_USB.kicad_sch`: replaced the 4 global labels RLYx_CTRL at J6 pins 7–10 with no-connect flags.

Checks:
| Check | Result |
|---|---|
| KiCad DRC (full board rules, MAINS rules unchanged) | **0 errors / 6 warnings.** All 6 are `lib_footprint_mismatch`, the same as the R7G baseline. No warning was suppressed |
| Unconnected pads / footprint errors | 0 / 0 |
| ERC | 0 errors / 0 warnings |
| Copper diff vs R7G | Changes only on nets RLY1_CTRL..RLY4_CTRL plus J6 pads 7–10 (net → none). Zone refill changes only on GND/+3V3. **No MAINS-class net changed** |
| sha256 PCB candidate | `f328c32b…c274` |

Still to do before candidate C could be accepted:
1. Visually review the RLY3/RLY4 reconnect routing. The router made a 45° staircase of many short segments. It is electrically fine, but it should be tidied into straight lines in KiCad, then DRC run again.
2. Decide whether to give up the relay LEDs in EVT, or to revise the HMI board with an I2C expander.
3. Run `bom_integrity.py` / CPL again if it is adopted (no parts are added).

## 6. Recommendation for the reviewer (not approval)
- **EVT short term:** C. It removes the hazard completely with no parts added, and DRC/ERC pass.
- **Long term:** C plus an I2C expander on the HMI board, so the LEDs show the commanded state from the firmware. Or A with a proper re-layout, if hardware-driven LEDs are required.
- Until a decision is made, **H1 is an open safety finding** on the R7G baseline. Do not plug the HMI cable into a system that drives a real load.

## 7. Notice to Codex (interface change — candidate only)
- If C is adopted: J6.7–10 = NC. The GPIO numbers stay the same (23/19/18/4 → relays). `hal_svc100din` needs no change, and nothing in the firmware drives the HMI relay LEDs today.
- If the HMI board gets an I2C expander later, a new driver is needed on the existing I2C bus (SDA GPIO21 / SCL GPIO22).
- Do not change any firmware until the user decides.
