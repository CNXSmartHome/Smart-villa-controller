"""Thermal (lumped enclosure) and cost comparison DIN 4M / 6M / 8M. [ESTIMATE] model, inputs commented."""
# dissipation at full rated load (A3 calcs): hot R_DS(on) x1.6
P = {'buck loss (0.555 A peak load, avg 0.2 A, eta 85 %)': 3.3*0.2/0.85 - 3.3*0.2,
     'ESP32-S3 average (150 mA)': 3.3*0.15, 'TPS4H160 4 x 0.5 A, 165 mOhm x1.6': 4*0.5**2*0.165*1.6,
     'Q1 3.46 A, 24 mOhm x1.6': 3.46**2*0.024*1.6, 'Q2 2.0 A, 96 mOhm x1.6': 2.0**2*0.096*1.6,
     'TPS26600 1.26 A, 150 mOhm x1.5': 1.26**2*0.15*1.5, 'F1 3.46 A, 27 mOhm': 3.46**2*0.027,
     'THVD2410 x2 driving (50 % duty)': 2*0.5*3.3*0.046, 'readback, bias, LEDs, misc': 0.12}
Pt = sum(P.values()); Ptyp = 1.0
for k, v in P.items(): print(f'  {v:5.2f} W  {k}')
print(f'  total full load {Pt:.2f} W, typical {Ptyp:.1f} W')
h = 7.0   # W/m2K natural convection + radiation for a small plastic enclosure inside a closed consumer unit [ESTIMATE 5-9]
for name, W in (('4M', 71.6), ('6M', 107.6), ('8M', 142.0)):
    Hh, D = 89.7, 60.0
    A = 2*(W*Hh + W*D) / 1e6           # front/back + top/bottom faces; side faces touch neighbours (contactors) -> excluded
    dT = Pt / (h * A); dTt = Ptyp / (h * A)
    print(f'{name}: effective area {A*1e4:.0f} cm2 -> internal rise {dT:.0f} K full load ({dTt:.0f} K typical); '
          f'at 45 C consumer-unit air: {45+dT:.0f} C (ESP32-S3-WROOM-1 max ambient 85 C; electrolytic 105 C life x2 per -10 K)')
print('--- cost per board @100 [ESTIMATE, USD]: parts from BOM A2 $17.01 + ECO adders')
base_parts = 17.01 + 0.9           # ECO-1..9 adders on Core ~ $0.9
rows = {
 '4M Option C': dict(pcb=2*1.35+0.4, smt=1.2+0.35+0.30, b2b=0.55, term=1.6, enc=4.0, labour=0.8, parts=base_parts),
 '4M Option B': dict(pcb=2*1.35+0.4, smt=1.2+0.30, b2b=0.55, term=1.6, enc=4.0, labour=0.8, parts=base_parts),
 '6M single PCB': dict(pcb=1.9, smt=1.2, b2b=0.0, term=1.4, enc=5.0, labour=0.4, parts=base_parts),
 '8M single PCB': dict(pcb=2.2, smt=1.2, b2b=0.0, term=1.4, enc=6.0, labour=0.4, parts=base_parts)}
for k, d in rows.items():
    print(f'  {k:14s} ' + ' '.join(f'{a}={v:.2f}' for a, v in d.items()) + f' | total {sum(d.values()):.2f}')
print('  5-unit order adders: second PCB design (stencil + setup) ~$25, bottom-side SMT setup ~$15 -> +$8/unit for 4M at 5 units [ESTIMATE]')
