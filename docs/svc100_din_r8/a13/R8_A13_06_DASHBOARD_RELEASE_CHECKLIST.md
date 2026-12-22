# RD-A13-06 — BOM, EVT dashboard, Prototype-5 release checklist

## BOM (regenerated from the A13 native netlists `reports/a13/`)
- ECO-PKG-1 is in the BOMs: 5 × SN74LVC1G74DCTR, C840104, TI.
- Integrity rev 6: 0 failures. Mutations 48/48.
- AVL rows for the 5 latches cite ECO-PKG-1, which is Approved.
- **ECO-PWR-1 BOM delta** (candidate, not in the BOMs until approved):

| Ref | Change | Part / LCSC / maker |
|---|---|---|
| U2 | TPS7B8633QKVURQ1 → LT3086EFE#TRPBF | C670380, Analog Devices (26 pcs) |
| U49 | new eFuse | TPS26624DRCR, C1879891, TI (122) |
| D38 | new 5 V crowbar TVS | SMBJ6.0A-Q, C1518355, Bourns (110) |
| C7 | 22 µF 16 V 1206 → 22 µF 50 V 2220 | FS55X226K500EHG, C784103, PSA (59,743) |
| C8 | 2.2 µF 16 V 0805 → 2.2 µF 50 V 1206 | CL31B225KBHNNNE, C50254, Samsung (Basic) |
| C9 + C90 | 220 µF → 2 × 150 µF SP-Cap | EEFCX0J151YR, C178635, Panasonic (3,447) |
| R147–R156, C87–C89, TP37–39 | programming parts | standard passives (Basic where available) |

## EVT dashboard (A13)

| # | Blocker | Status | A13 evidence | Next |
|---|---|---|---|---|
| E0 | BOM integrity + AVL change control | **PASS (data)** | 48/48; ECO-PKG-1 traced in the AVL | — |
| E1 | V-7 RS-485 | **OPEN** | A13-01: PTC+SIDAC clamps at ≤ 63 V, but 42 mid-impedance overstress cases; A: CM 69–87 V | Bourns/TI answers (enquiries drafted, not sent — needs PO OK) or bench A vs B |
| E3 | OVP / charge sharing | candidate | A13-02: 7.05× met with 2 × 150 µF (3.559 V, 41 mV margin); eFuse limits feed to 0.93 A | ECO-PWR-1 approval; clamp response data |
| E4 | 3V3 architecture | candidate | LT3086 single rail; ERC 0/0, parity = intended | ECO-PWR-1 approval |
| E11 | IR-PWR-01 buck HS short | candidate | SMBJ6.0A-Q → F2 clears; FB ≤ 1.65 V; C7/C8 50 V | ECO-PWR-1 approval; F2 I²t [VERIFY] |
| E5 | Decoupling placement | **PASS (CAD)** | loops > 6 mm: 13 → 3; mean 4.2 mm | 3 remaining at routing |
| E6 | DRC (rules unchanged) | PCB A **PASS (0 errors)**; PCB B OPEN | ECO-PKG-1 applied | ESP32 EP vias, USB-C NPTH (CM) |
| E7 | Routing / Schematic Freeze | OPEN | — | A14: freeze review after E1/E3/E4/E11 decisions |
| E8 | Mating (KEFA, B2B) | OPEN | — | PO drawings/STEP |
| E10 | Enclosure | CONDITIONAL | 99 mm both boards, ESP32 flush | printed sample |
| E12 | **RF keep-out (new)** | OPEN | J2 within the 15 mm keep-out radius of U1 | Espressif guideline check / move J2 or U1 |

## Prototype-5 release checklist (must all be true before asking for a fabrication GO)
1. Schematic Freeze approved by the reviewer (A14 target). V-7 and ECO-PWR-1 must be decided and merged with fresh ERC/netlist/parity.
2. Routing complete. PCB A/B DRC show 0 errors with **unchanged rules**; silkscreen warnings cleaned; zones refilled; connectivity 100 %.
3. Native netlist ↔ PCB pad parity 0 mismatches on both boards; B2B pin map cross-checked A ↔ B.
4. BOM: integrity 0 failures; every FIT ref resolved (SVC-100 11 / SVC-200 17 unresolved today); every safety part in the AVL with maker-verified LCSC; no MPN-equivalent clone; LUTE PTC decision closed.
5. Stock for 5 units plus spares confirmed on the order date. Consignment/RFQ items approved by the PO.
6. CM DFM sign-off: capability sheet vs drill/NPTH/pitch, stencil for TBU/SP-Cap/DFN, selective-solder keep-outs.
7. Mechanical: printed enclosure sample fits the 99 mm boards; terminal and B2B mating verified against vendor drawings.
8. Independent safety review of OVP, the V-7 fault matrix and the latch logic (not AI-only).
9. Gerber/drill/position/BOM package generated and SHA-256 manifested. **Upload to a fab only after PO approval.**
10. Energizing / fault-injection plan written for after fabrication. It is a separate approval, not part of the fab GO.

Gates today: Schematic Freeze, fabrication, energizing, fault injection, 230 VAC, external upload and production release are all **NO-GO**.
