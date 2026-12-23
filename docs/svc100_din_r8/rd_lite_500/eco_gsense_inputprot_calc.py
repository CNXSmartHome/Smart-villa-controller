"""ECO-GSENSE-NEG P0 input protection (reviewer item): compare (A) Schottky clamp on INB-/INA+ vs (B) level shift on both inputs.
Criterion from the reviewer: for every offset in the claimed detection range, BOTH TPS3700 inputs stay inside the 0..6.5 V
recommended operating range; the -0.3 V absolute maximum is not an operating range.
(B) INB- (over-voltage comparator): three-resistor network +3V3 -Rt- node -Rg- GSENSE, node -Rd- U8 GND:
    V_INB = c + k*Vg, c = V33/(Rt*G), k = 1/(Rg*G), G = 1/Rt + 1/Rg + 1/Rd. Positive trip when V_INB > VIT+ (396..404 mV).
    INA+ (under-voltage comparator): two-resistor network from the first study (100k / 27.4k), trip when V_INA < VIT- (387..400 mV)."""
import itertools
V33 = (3.25, 3.35); TOL = 0.01
VITp = (0.396, 0.404); VITm = (0.387, 0.400)
def inb(rt, rg, rd, v):
    G = 1/rt + 1/rg + 1/rd; return v/(rt*G), 1/(rg*G)
def ina(rt, rb, v):
    a = rb/(rt+rb); return a*v, 1-a
rows = []
for name, (rt, rg, rd) in {'B1: 36.5k / 10.0k / 5.11k': (36.5e3, 10e3, 5.11e3), 'B2: 33.2k / 10.0k / 4.53k': (33.2e3, 10e3, 4.53e3)}.items():
    pos, zero_b, zero_a, neg = [], [], [], []
    for v, kt, kg, kd in itertools.product(V33, *(((1-TOL), (1+TOL)),)*3):
        c, k = inb(rt*kt, rg*kg, rd*kd, v)
        for t in VITp: pos.append((t - c)/k)
        zero_b.append(-c/k)
    for v, kt, kb in itertools.product(V33, (1-TOL, 1+TOL), (1-TOL, 1+TOL)):
        c, k = ina(100e3*kt, 27.4e3*kb, v)
        for t in VITm: neg.append((t - c)/k)
        zero_a.append(-c/k)
    cov = max(max(zero_b), max(zero_a))   # most positive zero crossing limits the claimed range
    # GSENSE open: node set by R29 (pull-up to +3V3), the INA network (Rb+Rt to +3V3) and the INB network (Rg to node of Rt/Rd)
    op = {}
    for r29 in (1e6, 100e3):
        m = []
        for v, kt, kg, kd, k29 in itertools.product(V33, *(((1-TOL), (1+TOL)),)*4):
            Rt, Rg, Rd = rt*kt, rg*kg, rd*kd
            vth = v*Rd/(Rt+Rd); rth = Rg + Rt*Rd/(Rt+Rd); ra = (100e3+27.4e3)*kt
            vg = (v/(r29*k29) + v/ra + vth/rth)/(1/(r29*k29) + 1/ra + 1/rth)
            c, k = inb(Rt, Rg, Rd, v); m.append(c + k*vg - 0.404)
        op[r29] = min(m)
    c0, k0 = inb(rt, rg, rd, 3.30)
    rows.append(f'| {name} | {c0:.3f} V / {k0:.3f} | **+{min(pos):.3f} … +{max(pos):.3f} V** | **{min(neg):.3f} … {max(neg):.3f} V** | INB− ≥ 0 V down to {max(zero_b):.2f} V; INA+ down to {max(zero_a):.2f} V → claimed coverage {cov:.2f} … +3.3 V | {op[1e6]*1e3:+.0f} mV | {op[100e3]*1e3:+.0f} mV |')
hdr = ['| Option B network (Rt / Rg / Rd) | INB− at Vg = 0 / gain k | positive trip (worst case) | negative trip (worst case) | input range check | GSENSE open: INB− margin over VIT+max, R29 = 1 M | same, R29 = 100k |', '|---|---|---|---|---|---|---|']
txt = '\n'.join(hdr + rows); print(txt); open('eco_gsense_inputprot_calc.out', 'w').write(txt + '\n')
