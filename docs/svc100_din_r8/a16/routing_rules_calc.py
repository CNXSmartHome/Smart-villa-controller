"""A16 routing spec: conductor width per net class from IPC-2221B (conservative design chart fit):
I = k * dT^0.44 * A^0.725, A in mil^2, k = 0.048 external / 0.024 internal. Copper: outer 1 oz (35 um = 1.378 mil),
inner 0.5 oz (17.5 um) [ASSUMED JLC 4-layer standard stackup, VERIFY at order]. dT = 20 K. Widths are rounded UP to 0.05 mm.
Clearance per IPC-2221B Table 6-1: 31-150 V, B2 external uncoated = 0.6 mm; B1 internal = 0.1 mm; 0-15 V B2 = 0.1 mm."""
import math
def width(i, ext, oz, dt=20):
    k = 0.048 if ext else 0.024
    a = (i / (k * dt ** 0.44)) ** (1 / 0.725)       # mil^2
    w_mil = a / (1.378 * oz)
    return math.ceil(w_mil * 0.0254 / 0.05) * 0.05
CLASSES = [  # name, design current A, basis
    ('PWR_MAIN', 5.0, 'F1 4.5 A (JFC1206-1450FS) input path: 24V_IN, 24V_F, 24V_RAIL, 24V_OUT_SW(_X), RAIL_* switch nodes, their GND return'),
    ('OUT_CH', 2.0, 'TPS4H160B I_LIM max 2.0 A (R_CL 1.2k, ±20 %): OUT1-OUT6'),
    ('RB_PWR', 1.5, 'TPS26600 I_OL ~1.2 A: 24V_RB'),
    ('BUCK', 1.0, 'buck 5 V, L1 Isat 2 A: BUCK_SW, +5V_BUCK, 24V_BUCK (short loops, pour preferred)'),
    ('FIELD_SIG', 0.3, 'field-facing signals: RS-485 A/B (+ *_T), DI*_T, KEYCARD_T, WATER*_T, IR*, 24V_FIELD*, 24V_IR'),
    ('Default', 0.3, 'logic / 3V3 signals'),
]
print('| Net class | design current | outer 1 oz min width | inner 0.5 oz min width | basis |')
print('|---|---|---|---|---|')
for n, i, basis in CLASSES:
    print(f'| {n} | {i} A | {width(i, True, 1):.2f} mm | {width(i, False, 0.5):.2f} mm | {basis} |')
