# EVT-R5 - Main PCB stack-up (RD-52)

Manufacturer: JLCPCB, 4-layer, 1.6 mm, controlled-impedance stack-up JLC04161H-7628 (JLCPCB published stack-up; D).

| Layer | Material | Thickness | Use (SVC-100) |
|---|---|---|---|
| F.Cu | copper 1 oz | 0.035 mm | parts, MAINS (outer only), SELV signals |
| Prepreg | 7628 x1 | ~0.21 mm (JLC page 0.2 mm; KiCad board 0.2104 mm) | - |
| In1.Cu | copper 0.5 oz | 0.0175 mm | continuous SELV GND plane (outside MAINS_ISO) |
| Core | FR-4 | 1.065 mm | - |
| In2.Cu | copper 0.5 oz | 0.0175 mm | +3V3 pour + low-speed signals (outside MAINS_ISO) |
| Prepreg | 7628 x1 | ~0.21 mm | - |
| B.Cu | copper 1 oz | 0.035 mm | parts, MAINS (outer only), SELV signals |

- The KiCad board stack-up already matches this structure (G).
- Dielectric constant of 7628 differs between JLCPCB pages (4.6 on the stack-up page, 4.4 on the capabilities page). Board file uses 4.4. No controlled-impedance net exists on SVC-100 (SPI <= 20 MHz, USB FS), so this does not change routing.
- Finished thickness tolerance +/-10 % (D).
- Insulation: inner layers carry no copper inside MAINS_ISO (rule area, all layers); reinforced insulation relies on the 8.5 mm surface rules, not on prepreg thickness.
- "Actual" stack-up = the published manufacturer template. Order-specific confirmation (quote with stack-up drawing) is M and remains open in the release gates.
