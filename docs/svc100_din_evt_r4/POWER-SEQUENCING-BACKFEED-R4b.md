# EVT-R4b - LAN load switch sequencing and SPI backfeed protection

Evidence classes: D = datasheet, G = generator/netlist (native KiCad), C = calculation, A = assumption, M = measurement required.

## 1. TPS22918 (U17) pin mapping - verified

| DBV pin | TI Pin Functions table | R4 symbol (ChatGPT) | Result |
|---|---|---|---|
| 1 | VIN | VIN = +3V3 | PASS (D, G) |
| 2 | GND | GND | PASS |
| 3 | ON | ON = PSU_SENSE | PASS |
| 4 | CT | CT = LAN_CT (C62 1 nF) | PASS |
| 5 | QOD | QOD = LAN_3V3 (tied to VOUT) | PASS (D: allowed, internal ~25 ohm at 3.3 V, total CL <= 200 uF) |
| 6 | VOUT | LAN_3V3 | PASS |

The concern raised during R4 intake ("Q1 pinout differs") is withdrawn: the TI Pin Functions table for DBV matches the R4 symbol.

## 2. Enable / sequencing (C, from netlist values)

PSU_SENSE = PSU_OK x R13/(R12+R13) = PSU_OK x 100k/156k = 0.641 x PSU_OK.
PSU_OK is the TLV803M open-drain output pulled to +5V_PSU by R5 10k.

| Item | Value | Class |
|---|---|---|
| PSU_SENSE with PSU good (+5V_PSU = 5.0 V, no load from ON pin) | 3.21 V (> VIH min 1.0 V, < 5.5 V abs) | C + D |
| PSU_SENSE rise time constant ((R5+R12) // R13) x C15 = 39.8k x 100 nF | 4.0 ms; crosses 1.0 V after ~1.5 ms | C |
| PSU_SENSE fall time constant (R12 // R13) x C15 | 3.6 ms; < 1.0 V after 4.2 ms, < 0.5 V (VIL) after 6.7 ms | C |
| ON hysteresis | 107 mV typ - input edge is a clean RC ramp from a supervisor output, no chatter source | D + C |
| LAN_3V3 rise, CT = 1 nF (TI table, 3.3 V, 10-90 %) | 1.68 ms (formula SR = 0.55 x CT + 30 us/V -> 1.9 ms) | D |
| USB-only power (PSU absent) | PSU_OK low -> LAN rail OFF (intended: USB bench mode has no LAN) | G |
| +3V3 hold-up during the 4-7 ms turn-off ramp | not known (depends on +5V_PSU bulk C1 470 uF and load) | M |

Firmware requirements (ESP-IDF, no architecture change):
1. Treat LAN as absent while GPIO39 (PSU_SENSE) is low; ignore ETH_INT (it reads low when the module is unpowered).
2. After GPIO39 goes high: wait >= 5 ms (rail + margin), drive ETH_RST (GPIO15) low >= 500 us, release, wait >= 50 ms before the first SPI transaction (WIZnet reset timing).
3. On GPIO39 falling: stop the SPI driver, drive SCLK/MOSI/CS/RST low or high-Z (not required for safety with U18, but reduces buffer input activity).
4. SPI clock <= 20 MHz (added buffer delay, ribbon, adapter). Start bring-up at 8 MHz.

## 3. SPI backfeed - R4 as received (G + D)

| Path in R4 trial | Effect with LAN_3V3 = 0 V |
|---|---|
| ETH_SCLK / ETH_MOSI / ETH_CS / ETH_RST driven by ESP32 directly to J9 | ESP32 output high drives the module input ESD diodes into the module VDD; U17 QOD holds LAN_3V3 near 0 V with ~25 ohm, so the ESP32 pin sources current into a near-short through the diode. FAIL |
| R121 10k ETH_CS -> LAN_3V3 | ESP32 CS high back-powers LAN_3V3 through 10k (and QOD). FAIL |
| TPS22918 | load switch only; no reverse blocking spec, body diode VOUT -> VIN when VOUT > VIN (D) | not a backfeed barrier |

## 4. R4b hardware protection (implemented, G)

U18 = Nexperia 74LVC125APW, VCC = LAN_3V3, all OE tied GND:

| ESP32 net (GPIO) | U18 in -> out | Module-side net | J9 pin |
|---|---|---|---|
| ETH_SCLK (GPIO32) | 2 -> 3 -> R124 33R | LAN_SCLK | 3 |
| ETH_MOSI (GPIO33) | 5 -> 6 -> R125 33R | LAN_MOSI | 5 |
| ETH_CS (GPIO5) | 9 -> 8 | LAN_CS (R126 10k to LAN_3V3) | 9 |
| ETH_RST (GPIO15) | 12 -> 11 | LAN_RST (R127 10k to GND) | 12 |
| ETH_MISO (GPIO35, input only) | direct | ETH_MISO (R132 100k to GND) | 7 |
| ETH_INT (GPIO36, input only) | direct | ETH_INT (R122 10k to LAN_3V3) | 11 |

- 74LVC125A (Nexperia) specifies IOFF power-off leakage, VCC = 0 V, VI or VO = 5.5 V: max +/-10 uA (-40..85 C) (D). TI SN74LVC125A was rejected: its datasheet has no IOFF parameter (D).
- R121 moved to +3V3 (ESP32 side): CS idles high during ESP32 boot without touching LAN_3V3 (G).
- R123 4.7k pull-down on ETH_RST kept (GPIO15 strap, module held in reset); R127 holds LAN_RST low while U18 is unpowered/ramping (G).
- GPIO35/36 are input-only pins on ESP32: they cannot drive into the unpowered module (D: ESP32 pin list; G: no other driver on these nets).
- Worst-case residual: 4 x 10 uA IOFF into U18 with LAN off. No current path from +3V3 into LAN_3V3 remains in the netlist (check_netlist: "no ESP32-driven net reaches J9 directly", "R121 pull-up goes to +3V3").
- Rail capacitances: CIN on +3V3 = 3 x 22 uF + 1 uF + 100 nF parts; CL on LAN_3V3 = C61 1 uF + C63 100 nF + adapter 10.1 uF + module (A). CIN/CL ~ 6 (TI recommends ~10): reverse current through the U17 body diode at power-down is possible but flows from LAN_3V3 back into the larger +3V3 rail, harmless. M: scope LAN_3V3 and +3V3 at PSU removal.

Timing (C): 74LVC125A tpd max 4.8 ns at 3.0-3.6 V (D). At 20 MHz (25 ns half period) the added SCLK->data skew is the buffer delay on SCLK only (MOSI is buffered with the same delay, MISO returns directly), so the ESP32 sample window loses <= 4.8 ns + ribbon flight. A: acceptable at <= 20 MHz; M: verify with a scope at 20 MHz on the EVT unit.

Status: backfeed path closed in schematic and netlist (G). Electrical verification on hardware is M.
