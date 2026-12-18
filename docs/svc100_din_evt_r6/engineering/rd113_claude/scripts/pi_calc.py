#!/usr/bin/env python3
"""pi_calc.py : RD-109 power-integrity budget for SVC-100 EVT-R6 (class C calculation from datasheet nominal values;
every input is listed and must be confirmed against the exact datasheets / bench measurement before freeze).
IPC-2221 conductor sizing (I = k * dT^0.44 * A^0.725, A in mil^2; k = 0.048 external, 0.024 internal) - conservative
relative to IPC-2152 for these geometries. Copper: outer 1 oz (35 um), inner 0.5 oz (17.5 um). rho_Cu = 1.72e-8 ohm m @20C."""
import math
OZ = {1.0: 35e-6, 0.5: 17.5e-6}
def ipc2221(width_mm, oz, dT, internal):
    a = (width_mm / 0.0254) * (OZ[oz] / 25.4e-6)
    return (0.024 if internal else 0.048) * dT ** 0.44 * a ** 0.725
def r_mohm(width_mm, length_mm, oz, T=60):
    rho = 1.72e-8 * (1 + 0.00393 * (T - 20)); return rho * (length_mm * 1e-3) / (width_mm * 1e-3 * OZ[oz]) * 1e3
def via_r_mohm(drill_mm, plating_um=20, board_mm=1.6):
    a = math.pi * ((drill_mm / 2 + plating_um / 1000) ** 2 - (drill_mm / 2) ** 2) * 1e-6
    return 1.72e-8 * board_mm * 1e-3 / a * 1e3
print('# Load budget (A = assumption from datasheet nominal; M = to be measured)')
loads = [
    ('Relay coils G5NB-1A4-EL DC5, 4 x 200 mW (A)', 5.0, 4 * 0.200 / 5.0),
    ('ESP32-WROOM-32UE 3.3 V, Wi-Fi TX peak 0.50 A (A)', 3.3, 0.50),
    ('WIZ850io / W5500 via TPS22918, 0.16 A max (A)', 3.3, 0.16),
    ('CH340C + 74LVC + TLV803 + LEDs, 0.04 A (A)', 3.3, 0.04),
    ('+5V_FIELD via PTC 0.1 A (hold) (A)', 5.0, 0.10),
]
i33 = sum(i for n, v, i in loads if v == 3.3); eff = 0.85
i5_buck = 3.3 * i33 / (5.0 * eff)
i5 = i5_buck + sum(i for n, v, i in loads if v == 5.0)
for n, v, i in loads: print('  %-52s %4.1f V  %.3f A' % (n, v, i))
print('  3V3 peak %.2f A (AP63203 rated 2 A); buck input at 5 V, eff %.0f %%: %.2f A' % (i33, eff * 100, i5_buck))
print('  +5V total peak %.2f A; IRM-10-5 rated 2.0 A -> margin %.0f %%' % (i5, (2.0 - i5) / 2.0 * 100))
print('\n# Conductors (dT = 10 C)')
rows = [('+5V / +5V_PSU / RLY_5V outer track', 0.8, 1.0, False, i5, 2.0),
        ('relay coil COILx outer 0.2 mm (per relay)', 0.2, 1.0, False, 0.04, 0.04),
        ('LAN_3V3 / VBUS outer 0.4 mm', 0.4, 1.0, False, 0.5, 0.5),
        ('In2 +3V3 plane narrowest neck 1.6 mm (L1->U17)', 1.6, 0.5, True, i33, i33),
        ('In2 +3V3 plane neck 2.1 mm (L1->U2)', 2.1, 0.5, True, i33, i33)]
for n, w, oz, inner, ipk, iworst in rows:
    cap = ipc2221(w, oz, 10, inner)
    print('  %-48s capacity %.2f A @dT10 ; peak load %.2f A ; worst-case %.2f A -> %s' % (n, cap, ipk, iworst, 'OK' if cap >= iworst else 'CHECK'))
print('\n# Voltage drop examples (60 C)')
print('  +5V 0.8 mm x 60 mm outer: %.1f mohm -> %.1f mV at %.2f A' % (r_mohm(0.8, 60, 1.0), r_mohm(0.8, 60, 1.0) * i5, i5))
print('  In2 neck 1.6 mm x 4 mm: %.2f mohm -> %.2f mV at %.2f A' % (r_mohm(1.6, 4, 0.5), r_mohm(1.6, 4, 0.5) * i33, i33))
for d in (0.3, 0.4):
    r = via_r_mohm(d); print('  via drill %.1f mm, 20 um plating: %.2f mohm; IPC-2221 as barrel ~%.1f A @dT10' % (d, r, ipc2221(math.pi * d, 0.5, 10, True) * (20 / 17.5) ** 0.725))
print('\nRule adopted: power transitions use >= 2 vias 0.6/0.3 or 1 via 0.8/0.4 per 1 A; no neck-down below 0.8 mm on +5V group.')
