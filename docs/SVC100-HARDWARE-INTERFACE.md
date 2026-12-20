# SVC100-HARDWARE-INTERFACE — SVC-100 DIN EVT (R7G)

**Owner:** hardware (Claude). **Consumer:** firmware (Codex). This is the reference for the hardware–firmware interface of the SVC-100 DIN EVT main board, HMI board and LAN option. If the firmware needs something that disagrees with this document, report it. Do not change the hardware or the firmware in silence.

Source of truth used:
- R7G main board `hardware/kicad/rd140_claude/svc100_din_main_evt.kicad_pcb` (sha256 117a9748…);
- its schematic netlist;
- HMI board `hardware/kicad/svc100_din_hmi_evt/`;
- LAN adapter `hardware/kicad/svc100_lan_adapter/`.

Values come from CAD and datasheets. Timing values marked **(bench)** have not been measured.

---

## 1. Module and clocks
| Item | Value |
|---|---|
| MCU module | ESP32-WROOM-32UE-N4 (classic ESP32, dual core, 4 MB flash, **no PSRAM**, external antenna via U.FL) |
| Flash | 4 MB, DIO 40 MHz; partition table 4 MB dual-OTA (`partitions_kincony.csv`) |
| Console / programming | UART0 (IO1 TX / IO3 RX) → CH340C (U3) → USB-C J5. Auto-program: DTR/RTS → Q6/Q5 → IO0/EN |
| Antenna / RF | U.FL on U2 → external antenna; TX ceiling and country in RD-177 |

## 2. GPIO map (verified 39/39 against the board netlist)
| GPIO | Net | Dir | Active | Pull (on board) | Function / notes |
|---:|---|---|---|---|---|
| 23 | RLY1_CTRL | out | high | 4.7 k pull-down at the FET gate (behind 100 Ω) | Relay 1 gate (Q1). **R7I: no longer on the HMI cable (J6-7 = NC)** |
| 19 | RLY2_CTRL | out | high | idem | Relay 2 gate (Q2). R7I: J6-8 = NC |
| 18 | RLY3_CTRL | out | high | idem | Relay 3 gate (Q3). R7I: J6-9 = NC |
| 4 | RLY4_CTRL | out | high | idem | Relay 4 gate (Q4). R7I: J6-10 = NC. Strap pin (don't care) |
| 12 | RLY_ARM | out | edges | **R8 10 k pull-down** | Relay coil-supply keep-alive (§4). **MTDI strap: must be LOW at reset** (VDD_SDIO 3.3 V) |
| 14 | DI1 | in | **low** = contact closed | R71 47 k to +3V3, C31 100 nF | opto U11 |
| 27 | DI2 | in | low | 47 k, 100 nF | opto U12 |
| 26 | DI3 | in | low | 47 k, 100 nF | opto U13 |
| 25 | DI4 | in | low | 47 k, 100 nF | opto U14 |
| 34 | PULSE | in only | low | R110 47 k to +3V3 → R112 1 k → IO34; C35 100 nF on IO34 | opto U15, terminal "PLS" |
| 17 | RS485_TX | out | UART | R63 10 k pull-up | U4 D (auto-direction, §7) |
| 16 | RS485_RX | in | UART | R62 10 k pull-up | U4 R |
| 13 | BTN_SET | in | **low** | R52 10 k pull-up, C23 100 nF | HMI SET button (only button on DIN) |
| 2 | LED_STAT | out | **high** = LED on | — | HMI "NET" blue LED (1 k to LED). **Strap: must be low/floating at reset** |
| 39 | PSU_SENSE | in only | **high** = mains PSU OK | divider R12 56 k / R13 100 k from PSU_OK, C15 100 nF | also switches LAN power (U17 ON) |
| 21 | SDA | i/o | — | R53 4.7 k | HMI OLED pads (DNP) and U5 RTC (DNP) |
| 22 | SCL | out | — | R54 4.7 k | idem |
| 32 | ETH_SCLK | out | — | — | via U18 buffer → LAN |
| 33 | ETH_MOSI | out | — | — | via U18 |
| 35 | ETH_MISO | in only | — | R132 100 k pull-down | direct from J9 |
| 5 | ETH_CS | out | low | R121 10 k pull-up (+ R126 on LAN side) | via U18. Strap (high = OK) |
| 36 | ETH_INT | in only | low | R122 10 k to **LAN_3V3** | direct from J9 |
| 15 | ETH_RST | out | **low = W5500 in reset** | R123 4.7 k pull-down | via U18. MTDO strap (low = boot log silenced, OK) |
| 0 | IO0 | in | — | R51 10 k pull-up | BOOT button SW1 + CH340 auto-program |
| 1 / 3 | U0TXD / U0RXD | — | — | 100 Ω series | CH340C |
| EN | EN | — | — | R50 10 k, C22 1 µF; TLV803S 2.93 V (U7) on +3V3 | also **U16 nCLR** and **Q7 gate** (§4) |

Not used, not connected: module pads 17–22 and 32 (NC on WROOM-32UE).

## 3. Power domains
| Rail | Source | Notes |
|---|---|---|
| +5V_PSU | PS1 IRM-10-5 (mains) | present only with mains. Feeds the **relay coils (via Q8)**. Field 5 V (J3-8 via F5 PTC 0.1 A) is **not powered in EVT: F5 = DNP (R7I)** |
| +5V | +5V_PSU via D1 (B340A), **or** USB VBUS via U8 TPS2553 | U8 is **disabled when PSU_OK is high** (Q9 pulls USB_EN low) |
| +3V3 | U1 AP63203 buck from +5V | EN supervised by U7 (2.93 V) |
| LAN_3V3 | U17 TPS22918 from +3V3, ON = PSU_SENSE | **LAN is unpowered on USB-only power** |
| RLY_5V | Q8 (P-FET) from +5V_PSU, gated by RLY_INH | §4 |

**Consequences for firmware and bench work**
- On USB-only power, RLY_5V cannot come up, so the relays cannot energise. PSU_SENSE reads low, and LAN has no power.
- PSU_OK (TLV803M) asserts at +5V_PSU ≥ 4.38 V.
- PSU_SENSE high (about 3.2 V) means the mains PSU is OK.

## 4. Relay drive and the hardware inhibit
```
GPIOx ─── 100 Ω ─ Qn gate (AO3400A, 4.7 k to GND) ─ coil ─ RLY_5V
IO12 ─ 1 k ─ U16 74LVC1G123 B   (nA = GND, nCLR = EN, Rext 100 k 1 %, Cext 1 µF X5R)
U16 Q (ARM_Q, 100 k pull-down) ─ Q10 ─┐
EN ─────────────────────────────── Q7 ─┴─ RLY_INH (10 k pull-up to +5V_PSU) ─ Q8 gate → RLY_5V
```
RLY_5V is on only while **all** of the following hold:

| Condition | Meaning |
|---|---|
| EN high | The chip is running, +3V3 ≥ 2.93 V, and there is no CH340 reset |
| U16 Q high | A rising edge on IO12 within the last t_W |
| +5V_PSU present | Mains PSU is supplying power |

Each relay energises only if its gate is also high.

| Parameter | Value | Note |
|---|---|---|
| Trigger | **rising edge** on IO12 (B), retriggerable | a static high or a static low does not hold Q |
| t_W = K·R·C | about **100 ms** nominal (K ≈ 1). Assume 80–125 ms for X5R and K spread | **(bench)** must be measured |
| Firmware rule | rising-edge period ≤ **30 ms** (= toggle every 15 ms), and always < t_W,min / 2 | |
| De-energise after the last edge | ≤ t_W + RLY_5V decay + relay release (G5NB release plus diode flyback) — budget **≤ 200 ms** | **(bench)** |
| Coil | 5 V, 125 Ω (≈ 40 mA each, 160 mA for all four), flyback 1N4148W | |
| Relay LEDs on HMI | **not fitted in EVT (R7I)** | — |

**Reset behaviour (important correction to R7F RD-176 §4 and §8)**

| Event | EN pin | What de-energises the relays |
|---|---|---|
| Power-on, +3V3 brown-out < 2.93 V, CH340 auto-program, manual EN | **low** | U16 cleared and Q7 off at once; the gates are also low |
| Software reset (`esp_restart`), panic, Task/Interrupt WDT, RTC WDT, internal brown-out detector | **stays high** | The GPIOs go to input. The 4.7 k pull-downs drop the gates at once, and R8 pulls IO12 low, so U16 times out (≤ t_W). **EN does not help here.** |
| +5V_PSU loss (mains off) | — | RLY_5V collapses with +5V_PSU |

**Rules for firmware**
- Drive the gates and IO12 low **before** configuring them as outputs. Never drive IO12 high before the app runs.
- Keep a toggle on IO12 only while at least one relay is commanded on and the control loop is alive.
- **Do not** use IO12 as a generic output.
- The keep-alive is the second barrier. The gate level is the first. Do not rely on only one of them.

## 5. Digital inputs (DI1–DI4, PLS)
- Circuit: +5V → 330 Ω → 1N4148W → opto LED → 2.2 kΩ 1 W → terminal J3-n. A contact between the terminal and J3-6/7 (GND) turns the opto on, and the GPIO reads **low**.
- Field side: SMF28CA TVS at the terminal, PMEG6010 reverse clamp, and a 4.7 kΩ LED bypass. **Not galvanically isolated** (the opto gives protection, not isolation; J3 GND = board GND, SELV).
- Filtering: 47 kΩ × 100 nF gives τ ≈ 4.7 ms on release, so the edges are slow.
- **Firmware:** keep the software debounce (≥ 20 ms). Treat PULSE as a level/slow pulse input only. With τ ≈ 4.8 ms, a reliable pulse rate is about **≤ 50 Hz (bench)**.
- PCNT counting above that rate is not supported by this hardware.

## 6. Button and LEDs
- SET (IO13): active-low, 10 k pull-up, 100 nF. There is **no reset/factory button on the DIN board**. Any factory-reset gesture must use SET, for example long-hold at boot. That is a firmware decision.
- NET LED (IO2): active-high, about 0.3–1 mA. It must stay low at reset (strap).
- HMI PWR LED: on +3V3 (not controllable).
- HMI R1–R4 LEDs: **removed for EVT (R7I: D42–45/R142–145 DNP, J6-7…10 NC)**. Firmware must not assume any relay indication on the HMI.

## 7. RS485 (bus A)
| Item | Value |
|---|---|
| Transceiver | TI THVD1406 in **auto-direction** mode: RE̅ and SHDN̅ tied together and pulled high (R61) |
| UART | UART2, TX IO17, RX IO16, **no DE pin** (`de_gpio = -1`), mode `UART_MODE_UART` (not RS485 half-duplex with RTS) |
| Direction | Driver active while D is low; after a high D the driver turns off and the receiver is re-enabled after t_auto-dir (4–14 µs) |
| Idle | **TX must idle high** (R63 pull-up keeps the bus released during boot). Do not invert TX |
| Echo | none: the receiver is disabled while the driver is active |
| Fail-safe | the receiver output is high on an open, shorted or idle bus |
| Protection | SM712 TVS, PTC F3/F4 0.1 A in A/B |
| Termination | 120 Ω (R64) via jumper JP1 (fitted = terminated) |
| Default | 9600 8N1 (presence sensor) |

## 8. Ethernet option (W5500 on WIZ850io via LAN adapter, J9)
| Item | Value |
|---|---|
| SPI host | SPI2/HSPI via the **GPIO matrix** (not IOMUX): SCLK 32, MOSI 33, MISO 35, CS 5 |
| Clock | default **10 MHz**, ceiling **20 MHz** (EVT-R7 policy). Above about 26 MHz the GPIO-matrix input timing is not guaranteed |
| Buffer | U18 74LVC125 (Ioff) on SCLK/MOSI/CS/RST, OE tied low, VCC = LAN_3V3. MISO and INT come directly from J9 |
| Power | LAN_3V3 = U17 (ON = PSU_SENSE, 1 nF CT soft-start). **No LAN on USB-only power** |
| Reset | ETH_RST (IO15) low = reset (R123 pull-down). Firmware: wait for LAN_3V3 (PSU_SENSE high) plus soft-start (≥ 5 ms), drive IO15 high, then wait ≥ 50 ms before SPI (W5500 PLL lock) |
| INT | IO36, active-low, pulled up to LAN_3V3. **Floats low when LAN is unpowered or not fitted**, so poll it or ignore it unless LAN is present |
| Connector | J9 Amphenol 2×8 1.27 mm (pinout RD-166). 1 A/contact; load about 0.1 A |
| Detection | no presence pin. Use the Kconfig variant (`SVC_DIN_LAN_FITTED`) plus a W5500 VERSIONR read (0x04) |

## 9. I²C and RTC
I²C on IO21/IO22 with 4.7 k pull-ups. U5 (DS3231MZ) and BT1 are **DNP in EVT**. **Do not initialise the RTC.** The OLED pads on the HMI are unpopulated.

## 10. Boot strapping (must hold at every reset)
| Pin | Required | Board |
|---|---|---|
| IO0 | high (run) / low (download) | R51 pull-up, SW1, Q6 |
| IO2 | low or floating | LED via 1 k to GND on HMI → low ✓ |
| IO5 | high | R121 ✓ |
| IO12 (MTDI) | **low** (3.3 V flash) | R8 10 k ✓, plus U16 B input (high-Z) |
| IO15 (MTDO) | low (silent log) or high | R123 pull-down → low ✓ |
| IO4 | don't care | 4.7 k pull-down behind 100 Ω |

## 11. Variants
| | Wi-Fi only | Wi-Fi + LAN |
|---|---|---|
| Main board parts | LAN group not fitted: J9, U17, U18, C61–C63, R122, R124–R126, R132 (RD-166 proposal; R121/R123 stay) | all |
| Extra | — | adapter PCB, WIZ850io, 16-way 1.27 mm IDC cable, LAN bracket |
| IO35 / IO36 | **floating** (R132/R122 not fitted): do not enable inputs with interrupts | pulled |
| Firmware | `SVC_DIN_LAN_FITTED=n`, Ethernet disabled | `=y` |
| PSU_SENSE | used for status only | also gates LAN power |
| Note | the R7G schematic still marks the LAN group as **fitted** (one schematic). The Wi-Fi BOM is generated by the variant rule in RD-188 | |

## 12. Watchdog and timing summary
| Item | Value |
|---|---|
| Hardware relay keep-alive | t_W ≈ 100 ms (bench) |
| Firmware keep-alive policy (R7F code) | toggle 15 ms, stops if control heartbeat > 750 ms |
| Task WDT | 10 s, panic (sdkconfig.defaults) |
| EN supervisor | TLV803S 2.93 V, about 200 ms reset delay |
| PSU_OK supervisor | TLV803M 4.38 V, about 200 ms delay |

## 13. Findings for Codex (reported, not changed by hardware)
These came from the hardware-side review of the R7F firmware. Codex owns the code. Each item names the file and line in R7F `4ced635`.

| # | Severity | Item | Where |
|---|---|---|---|
| F1 | High | Web UI `POST /api/io` calls `relay_set()` without `control_remote_output_allowed()` or a fault-latch check. It can energise a relay during the presence-stale failsafe until the next control tick (≤ 250 ms), which gives repeated short closures | `components/webui/webui.c:425-449` |
| F2 | High | `relay_apply_safe()` forces the safe state **without the lock** if the lock is busy for more than 200 ms. If it interleaves with `s_relay_write(on)`, the DIN driver can end with gate high, shadow cleared and safe-latch cleared. Turning on any other relay then re-arms the keep-alive, so a channel that is logically off energises | `components/relay/relay.c:104-127`, `components/hal_svc100din/hal_svc100din.c:113-130,164-178` |
| F3 | High | OTA: no local safety self-test before `esp_ota_mark_app_valid_cancel_rollback()` (for example RLY_ARM/U16 check with relays off, PSU_SENSE plausibility). The image can be confirmed about 8 s after boot | `main/app_main.c:173-218` |
| F4 | High | OTA download path not implemented (`/api/ota` TODO). There is no secure boot, signed images or flash encryption in sdkconfig. Credentials sit in plain NVS. USB-C/CH340 lets anyone with physical access reflash | `components/webui/webui.c:696-705`, `sdkconfig.defaults` |
| F5 | Medium | MQTT staleness compares sender `ts_ms` with `svc_now_ms()` (**uptime**), which are different clocks. Commands without `ts_ms` skip the check. There is no duplicate or replay `id` check | `components/mqtt_bridge/mqtt_command.c:238-244`, `mqtt_bridge.c:140` |
| F6 | Medium | MQTT TLS option has no CA / cert bundle configured | `components/mqtt_bridge/mqtt_bridge.c:241-256` |
| F7 | Medium | `netmgr_rf_apply()` is never called (Wi-Fi bring-up TODO), so only the PHY cap (15 dBm) is active. The country stays at the IDF default until integrated | `components/netmgr/netmgr.c`, `netmgr_rf_apply.c` |
| F8 | Medium | Keep-alive task is unpinned at priority `configMAX_PRIORITIES-3` (22), below the Wi-Fi task (23). Starvation longer than t_W would drop the relays (nuisance, not unsafe). Pin it to core 1 and measure | `hal_svc100din.c:37-41,101-104` |
| F9 | Medium | Board health policy (`require_presence…`) is **not used**: `board_health_ota_ok()` is never called. The OTA gate uses `health_ota_gate_ok()` (all checks), and presence counts as "ran" when stale. In practice presence is therefore **not** an OTA gate, which meets the requirement, but the profile and the R7F RD-176 §10 text are misleading | `components/svc_hal/hal_board.c:198-219`, `components/health/health.c:41-52`, `presence.c:66-79` |
| F10 | Medium | `sdkconfig.defaults.esp32` selects the KinCony A8 target. The DIN defaults must be applied **after** it, so check the generated `sdkconfig` (`CONFIG_SVC_TARGET_SVC100_DIN_EVT=y`, `CONFIG_SVC_TARGET_KINCONY_A8` unset) | `sdkconfig.defaults.esp32`, `sdkconfig.defaults.svc100din` |
| F11 | Low | PSU_SENSE is read once at init only. Recommendation: report it and show "relay supply unavailable" | `hal_svc100din.c:108` |
| F12 | Low | DIN has no reset button (`button id 1`), so factory reset is unreachable. Factory reset also does not clear the Wi-Fi driver NVS namespace once Wi-Fi is implemented | `control.c:198-215`, `storage.c:360-375` |
| F13 | Low | Heartbeat age can wrap when `now` is read before a newer beat (another task), so one 15 ms toggle is skipped. Harmless against the 100 ms monostable | `hal_board.c:227-234` |
| F15 | Low | `rs485.c` sets `UART_MODE_RS485_HALF_DUPLEX` with RTS = -1. With the THVD1406 auto-direction transceiver the plain `UART_MODE_UART` is the matching mode (§7); verify on the bench | `components/rs485/rs485.c:80-81` |
| F14 | Info | The R7F RD-176 document says the EN reset path covers panic/OTA reboot. That is wrong (§4 above); the doc is corrected by this specification | `docs/…/r7f/RD-176_firmware_board_profile.md` |

## 14. Hardware items found (report before any change)
| # | Item | Proposal (not implemented) |
|---|---|---|
| H1 | **CLOSED in R7I (J6-7…10 NC).** Was: relay gate nets RLY1–4_CTRL run unbuffered to the HMI cable (J6-7…10). In the 1×10 PH cable, R1–R4 are adjacent conductors. A short between two of them while one relay is on can raise the other gate to mid-level, while the keep-alive is armed. Shorts to GND (J6-6) are safe | next revision: series resistor (for example 1 k) or a buffer for the HMI LED lines on the main board. Assessor FMEA item |
| H2 | HMI relay LEDs show the commanded gate, not RLY_5V | optional RLY_5V indication |
| H3 | Keep-alive timing capacitor C13 is X5R | C0G/film or a tighter tolerance if the bench shows too much spread |

### 14a. R7H update (2026-12-21)
- **F16 (new, Medium):** `SVC_TARGET_SVC100_DIN_EVT` has no `depends on IDF_TARGET_ESP32` and no compile-time guard, while the common `sdkconfig.defaults` defaults to `esp32s3`. See `docs/svc100_din_evt_r7/engineering/r7_claude/r7h/RD-193_firmware_handoff.md`.
- **Release blockers:** F1, F2, F3. F4 is split into F4a–F4f (OTA transport / signed images / Secure Boot / flash encryption / NVS / physical reflash).
- **H1:** single-fault simulation + candidate C (J6.7–10 NC) in `r7h/RD-191_HMI_relay_safety.md` — **merged in R7I (§14b)**.
- **J3 pin 8 (+5V_FIELD) is an output.** Do not back-feed PS1 (RD-192).

### 14b. R7I baseline change (2026-12-21, merged)
- **J6 pins 7–10 = NC.** RLY1–4_CTRL no longer go to the HMI cable (H1 closed in hardware; single-fault check in r7i/evidence/R7I_hmi_cable_check.txt). GPIO23/19/18/4 still drive the relays.
- **HMI relay LEDs D42–45 / R142–145 = DNP** for EVT. PWR (D40) and NET (D41, LED_STAT) stay.
- **F5 = DNP:** J3-8 "5V FIELD" carries no power in EVT (no PS1 back-feed path). DI1–4/PLS dry contacts are unaffected.
- PCBA fiducials added (main 3+3, HMI 3). No electrical effect.
