# EVT-R4b - keyed LAN connector, adapter, module mechanical compatibility

Evidence classes: D datasheet/vendor page, G generated/netlist, C calculation, A assumption, M measurement required.

## 1. Connector selection (J9 main, J1 adapter)

| Item | Selection | Class |
|---|---|---|
| Part | Wurth WR-BHD 61201621621: 2.54 mm, 2x8, straight THT male box header, shrouded (keyed) | D |
| Pin-to-pin length / body | 17.78 mm row span, body length 27.98 mm | D |
| Rating | 3 A per contact, 250 V, -40..125 C, PBT housing | D |
| Footprint | KiCad std `Connector_IDC:IDC-Header_2x08_P2.54mm_Vertical` (courtyard 9.9 x 29.0 mm), copied into svc_din.pretty | G |
| Cable | 16-way 1.27 mm flat ribbon, two IDC sockets, straight 1:1 (pin 1 to pin 1) | A (cable MPN still to pick: M) |
| Mating cycles | 30 | D |

Pinout (R4b, replaces the R4 draft; GPIO assignments unchanged): 1 LAN_3V3, 2 GND, 3 LAN_SCLK, 4 GND, 5 LAN_MOSI, 6 GND, 7 ETH_MISO, 8 GND, 9 LAN_CS, 10 GND, 11 ETH_INT, 12 LAN_RST, 13 LAN_3V3, 14 GND, 15 NC, 16 NC.
Reason: on a flat ribbon wire n is next to n-1 and n+1; every fast line (SCLK, MOSI, MISO, CS) now has a GND wire on both sides (R4 had MOSI-MISO-CS-RST-INT adjacent with no return).

## 2. Adapter (hardware/kicad/svc100_lan_adapter, generated, ERC 0)

J1 box header (same part) -> J2/J3 1x6 2.54 mm sockets (Wurth 61300611821) for the module J1/J2 headers; C1 10 uF + C2 100 nF on LAN_3V3.
End-to-end chain ESP32 GPIO -> U18 -> J9 -> ribbon -> adapter -> module pin: 12/12 PASS (check_lan_chain.py, G).
Module pin description used: WIZnet WIZ850io J1 = GND, GND, MOSI, SCLK, SCSn, INTn; J2 = GND, 3V3, 3V3, NC, RSTn, MISO (D).

NOT FOR FABRICATION: the distance between the module's two 1x6 headers is not given in text on any WIZnet or USR page reachable here (dimension drawings are images). No adapter PCB is laid out until the pitch is measured on both modules (M).

## 3. Module compatibility

| Item | WIZ850io | USR-ES1 | Class |
|---|---|---|---|
| Header form | 2 x (1x6) 2.54 mm | "dimensions and pin compatible with WIZ820io" (WIZnet maker page, third-party) | D / A |
| WIZ820io compatibility | "hardware compatible with WIZ820io" (WIZnet) | as above | D / A |
| Envelope | 23 x 25 (datasheet also 25.75) x 18 mm | 28.5 x 23 x 24 mm (USR datasheet; axis not labelled) | D |
| Supply | 141 mA typ (IDD) | >= 200 mA supply required (USR) | D |
| Pinout identical to WIZ850io | reference | not stated by USR datasheet | M |

Result: electrical pin compatibility USR-ES1 = NOT VERIFIED (A only). Power budget: 300 mA LAN allocation covers both (C), TPS22918 2 A max (D).

## 4. Enclosure fit (C, using gen_case_evt.py dimensions)

Enclosure: 6-module DIN, PCB top at z = 9.1 mm; cover inner top 23.9 mm above PCB in the shoulder (|y| > 20.3 mm from centre), 50.9 mm in the 45 mm nose. Existing RJ45 window: bottom end wall, centred at board x = 138.2 mm, z = 1.5..14 mm above PCB (made for the removed on-board RJ45).

| Concept | Result |
|---|---|
| A. Adapter + module stacked on main PCB, RJ45 through existing window | FAIL: sockets 8.5 + module PCB + jack put the RJ45 at ~10..24 mm above PCB; window is 1.5..14 mm; USR-ES1 (24 mm) also exceeds the 23.9 mm shoulder clearance (C/A) |
| B. Module on adapter in the nose, cable from J9 | geometrically possible in height (50.9 mm), but no wall opening exists for the jack; needs an enclosure change (front-face RJ45 or new side window) |
| C. External LAN (module in its own DIN housing, ribbon/cable out) | no fit issue inside SVC-100; needs a cable exit in the enclosure |

J9 itself (header 9.0 mm high, mated IDC socket + ribbon bend estimated <= 20 mm) sits at y = 89.9..118.9 mm, i.e. mostly under the nose: clearance >= 23.9 mm even in the shoulder part (C/A).

Conclusion: the main-PCB side (J9, U17, U18) is complete. Mechanical compatibility of WIZ850io / USR-ES1 with the EVT enclosure is NOT demonstrated. A reviewer decision on concept B or C plus caliper measurements (header pitch, jack height, PCB outline of both modules) is required before an adapter PCB is drawn.
