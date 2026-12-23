# RD-MODULE-01 — Modular carrier board feasibility (SVC-100 / SVC-200)

| | |
|---|---|
| Status | **Study only.** Baseline not changed; no schematic edit proposed yet. Fabrication / energising **NO-GO**. |
| Fixed requirements kept | Output count (4 / 6), RS-485 count (2 / 3), R8 GPIO mapping, hardware fail-safe (SFL, keep-alive, seen latches, hardware inhibit, CPU_PRESENT/GND sense), V-7, OVP, short-circuit protection |
| Cost data | `module_cost.py` → `module_cost.out`; base PCBA from `../cost_down/` (current BOM, ECO-PWR-1 and V-7 not included in any column) |

## 1. Architectures compared

| | A — R8 (today) | B — single PCB | C — universal carrier + modules |
|---|---|---|---|
| Boards | PCB A (power/outputs/safety) + PCB B (ESP32, RS-485, USB, RTC), 2×36 B2B | one board | PCB A becomes the carrier; plug-in ESP32-S3 DevKit, plug-in RS-485 modules, DC/DC module, optional opto-DI |
| Safety logic location | PCB A | same board | **must stay on the carrier, SMT** (not modular) |
| Housing | DIN 6M | needs 8M (RD-COST-04) | PCB B area moves onto the carrier (RS-485, RTC, DIP, buttons) plus a 70 × 25 mm DevKit footprint → **6M not shown to fit** [VERIFY layout] |
| PCBA @500, SVC-100 / SVC-200 | **27.56 / 33.95** | 23.82 / 30.21 | **38.67 / 45.82** (+11.1 / +11.9) |

Full quantity table (5 / 100 / 500 / 1000) in `module_cost.out`:

| qty | A SVC-100 | B | C | C − A | A SVC-200 | B | C | C − A |
|---|---|---|---|---|---|---|---|---|
| 5 | 92.73 | 88.35 | 124.65 | +31.92 | 104.74 | 100.36 | 137.86 | +33.12 |
| 100 | 34.01 | 30.08 | 47.84 | +13.83 | 41.47 | 37.54 | 56.20 | +14.73 |
| 500 | 27.56 | 23.82 | 38.67 | +11.11 | 33.95 | 30.21 | 45.82 | +11.88 |
| 1000 | 25.69 | 22.03 | 36.73 | +11.05 | 31.66 | 28.00 | 43.42 | +11.76 |

Included in C: DevKit price minus WROOM and the CPU-side parts it replaces, PCB B removed, B2B pair and its 144 THT joints removed, 2 × 1×22 sockets + 44 THT joints, CNX RS-485 daughter module per channel, K7805MT module instead of the LMR51610 block, opto-DI, 3 new extended feeders. **The DevKit alone (≈ $15.4 @392+ vs $3.1 for the module) explains the whole gap.**

## 2. Module candidates (MPN / supplier / LCSC / datasheet / stock as found Dec 2026)

### 2.1 MCU
| Item | MPN | Supplier / LCSC | Price | Stock | Notes |
|---|---|---|---|---|---|
| R8 (A) | ESP32-S3-WROOM-1-N8 (Espressif) | LCSC C2913198 | $4.02 @100, $3.86 @650 (listing); BOM uses $3.10 | 5,618 (one listing), another shows out of stock | SMT, Espressif land pattern |
| Plug-in (C) | ESP32-S3-DevKitC-1-N8 (Espressif) | LCSC C20438410 | $39.90 @1, $15.92 @200, $15.39 @392, $15.13 @1176 | listing, stock not shown | Future Electronics $18.75 @75+ |
| Socket | 1×22 female 2.54 mm, e.g. Liansheng FH-00131 class, Sullins NPPC221LFBN-RC (C7016042) | LCSC / JLC (wave/hand solder) | ≈ $0.19–0.25 (CN brands); Samtec/Preci-Dip $3–6 | — | THT |

Engineering findings for the DevKit (from the Espressif DevKitC-1 user guide — **[VERIFY against the current guide revision]**):
- **Power path:** the DevKit has its own 5 V→3.3 V LDO. Powering it from its 5 V pin bypasses the R8 3V3 path (LDO current limit, TLV431 clamp, TPS3700 OV latch, crowbar, PG_3V3). To keep OVP the carrier must feed the DevKit **3V3 pin** from the protected rail; back-feeding an unpowered LDO output and the USB 5 V back-feed path must be checked. Without that, **OVP requirement fails**.
- **GPIO mapping:** R8 uses IO48 (status LED) and IO38 (Field Bus B TX). Depending on DevKitC-1 board revision the on-board RGB LED sits on IO48 or IO38; on the IO38 revision it would load the FB_TX line → mapping conflict. Board revision must be locked in the BOM or the LED removed → supply risk.
- **CPU_PRESENT / GND sense:** R8 uses two dedicated presence pins and GSENSE on the B2B. A stock DevKit has no spare pins for this; the nearest option is to use DevKit GND pins at both header ends as presence contacts — possible but weaker than today's scheme and must be reviewed (hardware fail-safe).
- **Antenna:** same E12 problem; the DevKit's PCB antenna must overhang the carrier edge.
- **Mechanical:** 2.54 mm sockets in a DIN unit (vibration, contactor shock) need retention (clip or screw); fretting corrosion over life; 44 contacts in series with every signal.

### 2.2 RS-485
| Option | MPN / supplier / LCSC | Price | Fit to V-7 (57 V DC miswire, DM ±0.5 kV, CM ±1 kV) |
|---|---|---|---|
| R8 (A) | THVD2410DR (TI) + V-7 network (open) | $0.85 | ±70 V bus pins; V-7 network still being closed |
| Isolated module | TD301D485H-A — MORNSUN (LCSC C86844, stock 42) / YLPTEC (C2992416, stock 497); TD301D485H YLPTEC C2992421 $3.02 @510 | ≈ $3.0 | 2.5 kVDC isolation and bus **ESD** protection; MORNSUN recommends an external port protection circuit; **no DC fault rating found** → V-7 network still needed. "-A" auto-direction: 30 µs typ / 100 µs max turnaround (TDx01D485H datasheet) — check against Modbus/RoomBus timing at 115.2 kbaud. Isolation brings no benefit on RoomBus, which carries 24 V and GND in the same cable |
| Generic "TTL-RS485" boards (MAX485 class) | various | < $1 | −7…+12 V class; **fails V-7** — reject |
| **CNX RS-485 protection module** | our own daughter board: THVD2410 or MAX13442E + V-7 network on a small 2-layer PCB, keyed header | ≈ $0.9 per channel [ESTIMATE] | meets V-7 by design once V-7 closes; allows field replacement after a surge and V-7 iterations without re-spinning PCB A |

### 2.3 5 V DC/DC
| Option | MPN / supplier / LCSC | Input range | Price | Notes |
|---|---|---|---|---|
| R8 (A) | LMR51610XDBVR + L1 + passives | 4–65 V (abs 70 V) | block ≈ $0.86 | L1 to become 33 µH (A14) |
| MORNSUN | K7805MT-1000R4, SMD 9 × 7 mm (LCSC C2692189) | 6.5–36 V (24 V nom.) | $0.62 @400 (smbom), $1.14 (hqonline); xonelec $2.87 | 22 µF/50 V input cap needed above 30 V; **no reverse-polarity protection**; same footprint family as K7803/K7809/K7812 → **wrong-variant risk** |
| MORNSUN | K7805-1000R3, SIP 11.5 × 9 (LCSC C111280) | 8–36 V | $2.92 @1 | THT |
| TRACO | TSR 1-2450, SIP-3 | 6.5–36 V | £4.10 @100 (Farnell), $5.20 (Octopart) | TW origin, 5.35 Mh MTBF |
| TI | LMZM23601V5 (3.8 × 3 mm µSIP) | 4–36 V | DigiKey ≈ $6.5 @500 | PGOOD output |

Abs max of the module inputs (36 V class) is below the LMR51610's 65 V rating → input surge margin with the SMBJ33CA clamp must be re-checked (SMBJ33CA clamps ≈ 53 V at Ipp). This is a **rating reduction** for the 24 V input path unless an extra pre-regulator/clamp is added → K78/TSR/LMZM **not acceptable as drop-in**.

### 2.4 Digital inputs (optocoupler)
| Option | MPN / LCSC | Price | Notes |
|---|---|---|---|
| R8 (A) | series R + clamp diode into TCA9555 | block $0.21 | non-isolated, dry contact |
| Opto | EL3H7(B)(TA)-G Everlight, LCSC C32565 (SSOP-4, 3.75 kV, 80 V) | $0.05 @500, stock > 270 k | +$0.3 for 5 inputs; needs an input-side supply (24V_FIELD) and changes thresholds; isolation not required by the spec |

## 3. FMEA — new failure modes introduced by C (before any schematic proposal)

| # | Item / failure | Effect | Severity | Existing control in R8 | Needed in C | Verdict |
|---|---|---|---|---|---|---|
| F1 | DevKit socket: 3V3 or GND contact open | MCU resets / brown-out | low (outputs drop via keep-alive) | KA, SFL | retention + presence | OK if retained |
| F2 | DevKit powered via its own LDO (5 V pin) | 3V3 OV path bypassed → OVP lost | **high** | LDO + clamp + OV latch | feed protected 3V3 into DevKit 3V3 pin; verify back-feed | **blocker until verified** |
| F3 | DevKit board revision with RGB LED on IO38 | FB_TX loaded / corrupted | medium | — | lock revision or remove LED | supply risk |
| F4 | CPU_PRESENT scheme on a stock DevKit | presence not detected / falsely detected | **high** (hardware fail-safe input) | 2 dedicated pins + GSENSE | GND-pin presence contacts, review | **blocker until reviewed** |
| F5 | RS-485 module unplugged / wrong module | bus open or unprotected bus | medium | — | keyed header, module ID resistor read by IO expander | OK with keying |
| F6 | DC/DC module wrong variant (K7803/K7812 same footprint) | 3.3 V → UVLO (safe); 12 V → eFuse OVP must cut | high if ECO-PWR-1 absent | TPS7B86 path | ECO-PWR-1 OVP mandatory, incoming inspection | conditional |
| F7 | 36 V module input vs surge | input overstress | high | 65 V buck | added clamp/pre-reg | **rejects drop-in** |
| F8 | Socket fretting / vibration | intermittent signals | medium | soldered B2B (also THT) | gold contacts, retention | test needed |
| F9 | Module ESD during field swap | latent damage | medium | — | handling procedure | procedure |

## 4. Result

- **C costs ≈ +$11 per unit at 500 and +$32 at 5** and weakens three fail-safe items (F2, F4, F7) unless extra circuitry is added. It is **not recommended** for the product.
- **Useful parts of the modular idea:**
  1. **CNX RS-485 protection module** (our own daughter board) — keeps V-7 open for iteration and allows field replacement; ≈ +$0.9 per channel. Worth a focused review once V-7 is chosen.
  2. A DevKit-based carrier is a reasonable **lab/bring-up fixture** for firmware (Codex) while PCB B is being built — not for shipment.
- **B (single PCB)** remains the only architecture that reduces cost (−$3.7 @500), at the price of an 8M housing (PO decision, RD-COST-04).
- Nothing here changes Prototype-5 or the baseline; no schematic change is proposed.

## Sources
- LCSC ESP32-S3-DevKitC-1-N8 C20438410: https://lcsc.com/product-detail/WiFi-Modules_Espressif-Systems-ESP32-S3-DEVKITC-1-N8_C20438410.html ; Future Electronics: https://www.futureelectronics.com/p/3165276 ; LCSC ESP32-S3-WROOM-1-N8 C2913198: https://www.lcsc.com/product-image/C2913198.html
- MORNSUN K78_MT-1000R4 datasheet: https://www.mornsun-power.com/public/uploads/pdf/K78_MT-1000R4.pdf ; LCSC C2692189: https://datasheet.lcsc.com/lcsc/2304140030_MORNSUN-Guangzhou-S--T-K7805MT-1000R4_C2692189.pdf ; K7805-1000R3 C111280: https://datasheet.lcsc.com/lcsc/2304140030_MORNSUN-Guangzhou-S--T-K7805-1000R3_C111280.pdf
- TRACO TSR 1-2450: https://uk.farnell.com/tracopower/tsr-1-2450/converter-dc-dc-5v-1a-sip/dp/1696320 ; https://octopart.com/part/traco-power/TSR%201-2450
- TI LMZM23601: https://www.ti.com/product/LMZM23601 ; DigiKey LMZM23601V5SILT: https://www.digikey.ca/en/products/detail/texas-instruments/LMZM23601V5SILT/9371301
- MORNSUN TDx01D485H-A: https://www.mornsun-power.com/html/products-detail/TDx01D485H-A.html ; TDx01D485H datasheet: https://www.mornsun-power.com/public/uploads/pdf/TDx01D485H.pdf ; LCSC C86844, C2992416, C2992421
- Everlight EL3H7(B)(TA)-G LCSC C32565: https://lcsc.com/product-detail/Optocouplers-Phototransistor-Output_Everlight-Elec-EL3H7-B-TA-G_C32565.html
- Sockets: JLC NPPC221LFBN-RC C7016042: https://jlcpcb.com/partdetail/7982312-NPPC221LFBNRC/C7016042/C7016042 ; Liansheng FH-00131 C2829899
