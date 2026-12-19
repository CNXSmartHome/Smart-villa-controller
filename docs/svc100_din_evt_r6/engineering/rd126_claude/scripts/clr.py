#!/usr/bin/env python3
"""clr.py BOARD -> quick other-net copper clearance screen for all tracks/vias (no zones). min clearance 0.2 (0.3 FIELD)."""
import sys, collections
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import pcbgeom
from shapely.strtree import STRtree
FIELD = {'+5V_FIELD','485A','485B','DI1_T','DI2_T','DI3_T','DI4_T','PLS_T','RS_A','RS_B'}
b = pcbgeom.load(sys.argv[1])
items = list(b.pads) + list(b.tracks) + list(b.vias)
bad = collections.Counter(); ex = []
for L in ('F.Cu', 'B.Cu'):
    its = [i for i in items if L in i.layers]
    g = [i.geom for i in its]; tr = STRtree(g)
    for k, it in enumerate(its):
        if it.kind == 'pad': continue
        c = 0.3 if it.net in FIELD else 0.2
        for j in tr.query(g[k].buffer(c)):
            o = its[int(j)]
            if o is it or o.net == it.net: continue
            cc = max(c, 0.3 if o.net in FIELD else 0.2)
            d = g[k].distance(g[int(j)])
            if d < cc - 0.005:
                key = (it.kind, o.kind, 'short' if d == 0 else 'clr'); bad[key] += 1
                if len(ex) < 12: ex.append((L, it.net, o.net, o.label, round(d, 3), [round(v, 2) for v in g[k].centroid.coords[0]]))
vs = [v for v in b.vias]
hh = 0
pts = [(v.geom.centroid, 0.15 if v.geom.area < 0.4 else 0.2) for v in vs]
for i in range(len(pts)):
    for j in range(i + 1, len(pts)):
        if pts[i][0].distance(pts[j][0]) < pts[i][1] + pts[j][1] + 0.25: hh += 1
npth_hits = [(x.net, x.kind) for h in getattr(b, 'npth', []) for x in b.tracks + b.vias if x.geom.distance(h) < 0.15 - 1e-6]
print('violations', dict(bad), 'via hole pairs <0.25', hh, 'npth <0.15', len(npth_hits))
for e in npth_hits: print('  NPTH', e)
for e in ex: print(' ', e)
