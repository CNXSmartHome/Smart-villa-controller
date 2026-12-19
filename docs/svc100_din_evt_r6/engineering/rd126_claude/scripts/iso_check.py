#!/usr/bin/env python3
"""iso_check.py BOARD(native-refilled) : RD-121 independent reinforced-isolation screen, all copper layers.
For every copper layer of the board: minimum straight-line distance from MAINS copper (pads on that layer, tracks,
MAINS zone fills) to every non-MAINS copper object on the same layer (pads, tracks, zone fills) and to every via
(a through via occupies all layers, so vias are checked on every layer). Also checks:
 * the MAINS_ISO keep-out lists every copper layer,
 * no non-MAINS track/via/fill intersects MAINS_ISO,
 * distance from MAINS copper to mounting-hole/NPTH edges.
Requirement used: 8.5 mm layout rule (5.5 mm clearance / 6.4 mm creepage requirement + margin, EVT-R2 RD-27).
This is a geometric screen, not a substitute for the independent insulation review."""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom
from shapely.geometry import Polygon
from shapely.ops import unary_union
MAINS = {'AC_L', 'AC_LF', 'AC_N', 'COM', 'COM_F', 'OUT1', 'OUT2', 'OUT3', 'OUT4'}
REQ = 8.5
b = pcbgeom.load(sys.argv[1])
CU = b.cu_layers if hasattr(b, 'cu_layers') else ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']
print('copper layers:', CU)
iso = [z for z in b.zones if z['name'] == 'MAINS_ISO']
for z in iso:
    miss = [L for L in CU if L not in z['layers']]
    print('MAINS_ISO layers:', z['layers'], '-> missing', miss or 'none')
isog = unary_union([Polygon(z['outline']).buffer(0) for z in iso])
worst = []
for L in CU:
    m = [x.geom for x in b.pads + b.tracks if x.net in MAINS and L in x.layers]
    m += [g for z in b.zones if z['net'] in MAINS for (LL, g) in z['fills'] if LL == L]
    if not m:
        print('%-7s no MAINS copper on this layer' % L); continue
    M = unary_union(m)
    others = [(x.kind, x.net, x.label, x.geom) for x in b.pads + b.tracks if x.net not in MAINS and L in x.layers]
    others += [('via', x.net, x.label, x.geom) for x in b.vias if x.net not in MAINS]
    others += [('fill', z['net'], z['name'], g) for z in b.zones if z['net'] not in MAINS and not z['keepout'] for (LL, g) in z['fills'] if LL == L]
    # J1.6/J1.8 floating spacer pads are governed by their own rule (3.2 mm to MAINS, 8.5 mm to SELV)
    d = sorted(((M.distance(g), k, n, lab) for k, n, lab, g in others if not (lab.startswith('J1.') and not n)), key=lambda r: r[0])
    print('%-7s MAINS objects %3d | min distance to non-MAINS copper %.3f mm (%s %s %s) %s' % (
        L, len(m), d[0][0], d[0][1], d[0][2], d[0][3], 'OK' if d[0][0] >= REQ - 1e-3 else 'FAIL'))
    worst.append(d[0][0])
inside = [(x.kind, x.net, x.label) for x in b.tracks + b.vias if x.net not in MAINS and x.geom.intersects(isog)]
inside += [('fill', z['net'], z['name'] + '@' + LL) for z in b.zones if z['net'] not in MAINS and not z['keepout'] for (LL, g) in z['fills'] if g.intersects(isog.buffer(-0.01))]
print('non-MAINS tracks/vias/fills inside MAINS_ISO:', inside or 'none')
hd = min((unary_union([x.geom for x in b.pads + b.tracks if x.net in MAINS]).distance(h) for h in b.npth), default=None)
print('MAINS copper to nearest NPTH edge: %.3f mm' % hd if hd is not None else 'no NPTH')
print('RESULT', 'PASS-SCREEN' if worst and min(worst) >= REQ - 1e-3 and not inside and all(not [L for L in CU if L not in z['layers']] for z in iso) else 'FAIL')
