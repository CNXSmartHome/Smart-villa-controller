#!/usr/bin/env python3
"""conn.py BOARD -> estimated open connections per net (pads+tracks+vias; GND/+3V3 plane joins all their vias and
multi-layer pads; outer-layer GND fills are ignored = pessimistic). Native KiCad refill+DRC is authoritative."""
import sys, collections
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import pcbgeom
from shapely.strtree import STRtree
b = pcbgeom.load(sys.argv[1])
items = list(b.pads) + list(b.tracks) + list(b.vias)
par = list(range(len(items)+2)); PL = {'GND': len(items), '+3V3': len(items)+1}
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
def u(a, c): par[f(a)] = f(c)
by = collections.defaultdict(list)
for i, it in enumerate(items): by[it.net].append(i)
for net, idx in by.items():
    if not net: continue
    g = [items[i].geom for i in idx]; tr = STRtree(g)
    for k, i in enumerate(idx):
        for j in tr.query(g[k]):
            jj = idx[int(j)]
            if jj <= i: continue
            if set(items[i].layers) & set(items[jj].layers) and g[k].intersects(g[int(j)]): u(i, jj)
        it = items[i]
        if net in PL and (it.kind == 'via' or (it.kind == 'pad' and len([l for l in it.layers if l.endswith('.Cu')]) > 2)): u(i, PL[net])
res = {}
for net, idx in by.items():
    if not net: continue
    pads = [i for i in idx if items[i].kind == 'pad']
    comps = {f(i) for i in pads}
    if len(comps) > 1: res[net] = (len(comps) - 1, sorted({items[i].label for i in pads if f(i) != f(pads[0])})[:6])
tot = sum(v[0] for v in res.values())
print('ESTIMATED OPEN', tot, 'in', len(res), 'nets')
for k, v in sorted(res.items(), key=lambda x: -x[1][0]): print(' %-12s %3d %s' % (k, v[0], ' '.join(v[1])))
