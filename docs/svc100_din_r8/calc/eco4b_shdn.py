"""ECO-4 rev B: passive SHDN network for TPS26600 (SLVSDG2G §7.5, §9.3.5.7): PG_24V -> Rs -> SHDN, SHDN -> Rpd (two in parallel) -> GND.
SHDN internal source: open-circuit 2.0-3.4 V, must sink 10 uA at 0.4 V to hold low  -> modelled as 0..10 uA source (OFF cases use 10 uA, ON cases 0 uA).
Thresholds: falling (turn-off) 0.55 V min; turn-on guaranteed at >= 1.0 V. PG_24V: TPS3808 open drain, 10 k pull-up to 3V3, VOL <= 0.4 V @ 1 mA (VDD >= 1.8 V), undefined below VDD 0.8 V.
Resistors 1 %. 3V3 = 3.175..3.373 V."""
import itertools
def vshdn(v_src, r_src, rpd, i_int):      # Thevenin: source v_src through r_src, rpd to GND, internal current into node
    g = 1/r_src + 1/rpd
    return (v_src/r_src + i_int) / g
best = []
for Rs in (10e3, 15e3, 22e3, 33e3):
    for Rp1 in (33e3, 47e3, 56e3, 68e3):
        res = {}
        # ON: PG high, 3V3 min, PG pull-up 10k loaded by Rs+Rpd, internal 0, tolerances adverse (Rs +1 %, Rpd -1 %)
        rpd = Rp1/2*0.99; rs = Rs*1.01
        vpg = 3.175 * (rs + rpd) / (10e3*1.01 + rs + rpd)
        res['on'] = vshdn(vpg, rs, rpd, 0.0)
        # OFF a: PG low 0.4 V, internal 10 uA, Rpd +1 % (one of two present), Rs -1 %
        rs_m = Rs*0.99
        res['off_pg_low'] = vshdn(0.4, rs_m, Rp1/2*1.01, 10e-6)
        res['off_pg_low_1open'] = vshdn(0.4, rs_m, Rp1*1.01, 10e-6)
        # OFF b: 3V3 rail floating at 0.8 V (TPS3808 undefined), source = rail through 10k + Rs
        res['off_rail08'] = vshdn(0.8, 10e3*0.99 + rs_m, Rp1/2*1.01, 10e-6)
        res['off_rail08_1open'] = vshdn(0.8, 10e3*0.99 + rs_m, Rp1*1.01, 10e-6)
        ok = res['on'] >= 1.10 and max(v for k, v in res.items() if k != 'on') <= 0.50
        best.append((ok, Rs, Rp1, res))
for ok, Rs, Rp1, r in best:
    if ok: print(f'OK  Rs {Rs/1e3:.0f}k  Rpd 2x{Rp1/1e3:.0f}k : ' + ' '.join(f'{k}={v:.3f}' for k, v in r.items()))
print('chosen ->', [ (b[1], b[2]) for b in best if b[0]][:3])

# ---- Pass 2: three pull-downs in parallel (one open leaves 2/3 of the conductance), finer Rs grid ----
print('\nPass 2: Rpd = 3 in parallel')
best2 = []
for Rs in (12e3, 15e3, 18e3, 22e3, 27e3):
    for Rp1 in (33e3, 39e3, 47e3, 56e3, 68e3):
        r3, r2 = Rp1/3, Rp1/2
        rs, rs_m = Rs*1.01, Rs*0.99
        vpg = 3.175 * (rs + r3*0.99) / (10e3*1.01 + rs + r3*0.99)
        res = {'on': vshdn(vpg, rs, r3*0.99, 0.0),
               'off_pg_low': vshdn(0.4, rs_m, r3*1.01, 10e-6), 'off_pg_low_1open': vshdn(0.4, rs_m, r2*1.01, 10e-6),
               'off_rail08': vshdn(0.8, 10e3*0.99 + rs_m, r3*1.01, 10e-6), 'off_rail08_1open': vshdn(0.8, 10e3*0.99 + rs_m, r2*1.01, 10e-6)}
        ok = res['on'] >= 1.10 and max(v for k, v in res.items() if k != 'on') <= 0.50
        best2.append((ok, Rs, Rp1, res))
        if ok: print(f'OK  Rs {Rs/1e3:.0f}k  Rpd 3x{Rp1/1e3:.0f}k : ' + ' '.join(f'{k}={v:.3f}' for k, v in res.items()))
oks = [b for b in best2 if b[0]]
if oks:
    sel = max(oks, key=lambda b: min(b[3]['on'] - 1.10, 0.50 - max(v for k, v in b[3].items() if k != 'on')))
    print('SELECTED (max min-margin):', f'Rs {sel[1]/1e3:.0f}k, Rpd 3x{sel[2]/1e3:.0f}k', {k: round(v, 3) for k, v in sel[3].items()})
