# RD-155 — ESP32 RF review (EVT-R7, engineering only — analysis, no board change)

## 1. Actual module
- The schematic has U2 = **ESP32-WROOM-32UE-N4** (Value field), footprint `svc_din:ESP32-WROOM-32UE`, placed at (110, 99.3) on F.Cu.
- It is an **ESP32 (D0WD-V3), not an ESP32-S3**. It has **no PCB antenna**; the RF output is a U.FL (IPEX gen-1) connector on the module itself.
- The firmware tree also has an `esp32s3` sdkconfig for another target. Hardware and firmware must agree on `CONFIG_IDF_TARGET=esp32` for this board (open point for firmware).

## 2. Antenna keep-out on every copper layer
- The WROOM-32UE datasheet defines **no PCB-antenna keep-out** (only the -32E needs one). Espressif's "keep all layers clear under the IPEX connector" applies to an IPEX on the base board; on this board the connector is on the module.
- **Board check** (`RD155_module_area.txt`): the U2 footprint has **no rule area or keep-out**.
- Under the module body (18 × 19.2 mm) the reference planes are mostly continuous:

  | Layer | Coverage |
  |---|---|
  | In1 GND | 91 % |
  | In4 GND | 91 % |
  | In3 +3V3 | 84 % |

  The missing area is antipads around vias and around the module's thermal vias.
- **Not applicable:** nothing has to be cleared for an antenna on any layer of this board.
- **Footprint note carried over from earlier reviews:** the module footprint uses 0.2 mm thermal vias. Drill capability must be confirmed with the PCB maker, or the vias changed to 0.3 mm.

## 3. Effect of the Ethernet SPI (and other signals) under the module
- Inside the module pad ring:
  - ETH_SCLK: F.Cu ≈ 12.6 mm + In2 9.0 mm, 2 vias.
  - ETH_MOSI: F.Cu ≈ 13.6 mm.
  - ETH_MISO: In2 10.0 mm, 1 via.
  - Plus many other SELV nets, which were already there in F1. These are the same RF-unrelated control signals; In2 also carries the +5V_PSU distribution.
- **Assessment:**
  - The RF front end is inside the module's metal shield can, and the antenna is remote, off-board via coax.
  - The SPI clock (≤ 20 MHz, RD-153) with edges of a few ns has little energy near 2.4 GHz.
  - The more relevant coupling path is the module's own crystal and flash lines through the module PCB. Continuous In1 GND (91 %) under the module mitigates it.
  - Risk is low but **not measured**.
- **EVT test proposal:** with Ethernet traffic running at the target SPI clock, compare Wi-Fi RSSI, TX power and throughput with Ethernet active and idle. Use a conducted measurement at the U.FL if a test cable is available.

## 4. DIN enclosure
- **Existing enclosure model:** `docs/svc100_din_evt_layout/ENCLOSURE-INTERFERENCE-R2.md` and `hardware/enclosure/svc100_din_evt/gen_case_evt.py` already include a **1.37 mm coax from the module U.FL to an SMA bulkhead** in the case wall.
  - Reported gaps: SMA to PS1 4.25 mm, **coax to PS1 2.00 mm**, coax to HMI harness 4.82 mm, coax to cover 7.75 mm.
  - SMA bulkhead to the nearest MAINS part (RV1) is 52 mm.
- **Open points for the reviewer:**
  1. **The interference model is from EVT-R2 placement**, so it must be re-run with the `ae51b55` board positions before EVT. Placement has changed in later revisions, so the gaps quoted above are not confirmed for the current board.
  2. **Coax 2.00 mm from PS1** (MAINS AC-DC module):
     - The SMA bulkhead is accessible metal on SELV/GND. PS1 is an encapsulated, certified module, but the coax route next to a MAINS body is an **insulation question** for the independent insulation review.
     - Its outer jacket would act as supplementary insulation only if it is rated for that.
     - Recommendation: route the coax with ≥ 8.5 mm air distance to PS1 and to every MAINS part, or fix it to the cover side with a clip.
  3. **Metal consumer units:** inside a metal consumer unit or one with a metal door, Wi-Fi range depends on the SMA antenna being **outside** the metal enclosure.
     - The installation instructions must state this.
     - The antenna and cable type must match the module's RF certification (external-antenna gain limits in the WROOM-32UE certification). This is a component and regulatory decision for the owner.
