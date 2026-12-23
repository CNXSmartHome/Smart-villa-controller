"""ECO-GSENSE-NEG (focused single-PCB candidate, reviewer disposition on 7e8fc6b): worst-case trip analysis for detecting a
NEGATIVE ground offset with the unused TPS3700 comparator A (U8). Study only; Standard baseline unchanged.
Network: +3V3 --Rt-- INA+ --Rb-- GSENSE (Kelvin from the CPU-section ground). V_INA = a*V33 + (1-a)*Vg, a = Rb/(Rt+Rb).
OUTA (open drain) goes LOW when V_INA falls below V_IT- (387..400 mV, TI SBVS: VIT+ 396..404 mV, Vhys <= 12 mV),
and releases when V_INA rises above V_IT+. Wired-AND with OUTB (existing positive-offset detector) into GND_OK.
Vg_trip(neg) = (V_IT- - a*V33)/(1-a)."""
import itertools
V33 = (3.25, 3.30, 3.35)            # +3V3 rail [ASSUMED +/-1.5 %, TPS7B8633 accuracy to VERIFY; PG_3V3 window separate]
VITm = (0.387, 0.3945, 0.400); VITp = (0.396, 0.400, 0.404)
TOL = 0.01                           # 1 % resistors
def a_of(rt, rb): return rb / (rt + rb)
out = []
for rt, rb in ((100e3, 27.4e3), (100e3, 30.1e3), (100e3, 24.9e3)):
    trips = []; rel = []; va0 = []
    for v, vt, vtp, kt, kb in itertools.product(V33, VITm, VITp, (1 - TOL, 1 + TOL), (1 - TOL, 1 + TOL)):
        a = a_of(rt * kt, rb * kb)
        trips.append((vt - a * v) / (1 - a)); rel.append((vtp - a * v) / (1 - a)); va0.append(a * v)
    ib = 3.35 / (rt * 0.99 + rb * 0.99)
    vmin_in = lambda vg: max(a_of(rt*1.01, rb*0.99) * 3.25 + (1 - a_of(rt*1.01, rb*0.99)) * vg, -9)
    out.append(f'| {rt/1e3:.0f}k / {rb/1e3:.1f}k | {min(va0):.3f}–{max(va0):.3f} V | **{min(trips):.3f} … {max(trips):.3f} V** | {min(rel):.3f} … {max(rel):.3f} V | '
               f'{ib*1e6:.0f} µA | {-(a_of(rt*1.01, rb*0.99)*3.25)/(1-a_of(rt*1.01, rb*0.99)):.2f} V |')
hdr = ['| Rt / Rb | INA+ at Vg = 0 | negative trip Vg (worst case) | release Vg | bias current into GSENSE | Vg where INA+ reaches 0 V (worst) |', '|---|---|---|---|---|---|']
txt = '\n'.join(hdr + out)
print(txt); open('eco_gsense_neg_calc.out', 'w').write(txt + '\n')
