# EVT-R5 RD-51 - WIZ850io nose-mounted LAN (concept B): preliminary CAD result

Classes: D datasheet/drawing, R reviewer-read drawing, C CAD/calculation, A assumption, M sample measurement (mandatory before freeze).

## Inputs
| Item | Value | Class |
|---|---|---|
| Module PCB / thickness | 23 x 25 mm (datasheet text 23 x 25.75 x 18), 1.6 mm | D/R |
| Stack | RJ45 13.61 + PCB 1.6 + pin header 8.54 (= 6.00 pin + 2.54 spacer) = 25.75 mm | D (datasheet text) |
| Header rows | 2 x 1x6, 2.54 mm pitch, rows 20.32 mm apart | R |
| RJ45 width / front edge to first pin | 16.10 mm / 9.10 mm | R |
| RJ45 depth along plug axis | 21 mm | A |
| Which header is on which side, where pin 1 is | not in any text source | **M - reverse insertion risk until confirmed; the adapter assumes pin 1 nearest the RJ45** |
| Female socket height (Wurth 61300611821) | 8.5 mm | A |

## Adapter (hardware/kicad/svc100_lan_adapter)
- 32 x 37 mm, 2 layers. J2/J3 1x6 sockets 20.32 mm apart (pin 1 at 3.0 mm below the top edge); J1 Wurth 61201621621 rotated 90 deg along the bottom edge (outside the module shadow); C1 10 uF + C2 100 nF beside J3 pins 2/3.
- Schematic ERC 0. Chain check ESP32 -> U18 -> J9 -> ribbon -> J1 -> module pin: 12/12 PASS (G).
- Mounting: the bracket clamps the adapter; M2.5 holes are not yet placed (they follow the chosen variant).

## Enclosure CAD (hardware/enclosure/svc100_din_evt/r5_lan, gen_lan_nose_r5.py)
Model: module PCB vertical (normal X), RJ45 plugs along +Z through the front face, RJ45 front flush with the inner face (z 60, wall 2 mm), adapter behind the module, bracket arms to the side wall below the module, blanking insert = plug + 1.5 mm flange for the WiFi SKU. Interference is checked against every solid of svc100_din_assembly.step and the as-built HMI board.

| | B1: module left of the H3 screw post | B2: module at the right wall |
|---|---|---|
| RJ45 / opening (x) | 27.1-40.8 / 26.8-41.1 mm | 36.4-50.0 / 36.1-50.3 mm |
| H3 enclosure screw post (45.5, -2), d 7.5 mm, full nose height | clear | **collides** -> H3 must move (main PCB hole + cover post) |
| HMI PCB (as built, right edge x = 40) | **collides** -> right edge must be <= 24.5 mm (cut 15.5 mm), button (x 31) and the 2 right posts (37, +/-9) move | **collides** -> right edge <= 33.8 mm (cut 6.2 mm), the 2 right posts move |
| HMI harness J6 -> HMI | collides with adapter/bracket -> harness must be re-routed (cable only) | same |
| Main PCB parts | J1 box header hits relay K4 top (fixable: shorter adapter) | clear |
| Cover with opening | clear except HMI posts | clear except the H3 post |

## Result
Concept B does **not** fit the EVT-R3 enclosure + HMI as they are. RD-53 says to preserve the routed HMI board, so the HMI was not changed here. Least change: **B2**. It needs three things: move H3 and its cover post, shorten the HMI right end by >= 6.2 mm and move its 2 right posts, and re-route the HMI harness. Reviewer decision required. Physical sample measurement remains mandatory before freeze. USR-ES1: not modelled (RD-51).
