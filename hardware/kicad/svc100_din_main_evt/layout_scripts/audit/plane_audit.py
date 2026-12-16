#!/usr/bin/env python3
"""plane_audit.py (v2, RD-78) — power-plane / zone-fill audit from the fill KiCad wrote into the board.
usage: python3 plane_audit.py board.kicad_pcb [--src REF.PAD] [--load REF.PAD ...] [--net +3V3 --layer In2.Cu]
Requires pcbgeom.py next to this file and shapely >= 2.0. Run it on a board saved right after a KiCad refill.

Sections
 1. Zone inventory: uuid, name, net, layers, island count/area per layer.
 2. Island connectivity (electrical, union-find): for every fill island, the pads and items it is joined to.
    An island whose component holds no pad and no other copper is ISOLATED (what KiCad reports as isolated_copper).
    An island joined only to vias/tracks but no pad is FLOATING.
 3. Net completeness from pads: missing links per net (pad groups - 1), same rule as conn_check.
 4. Plane bottleneck (optional, --src/--load): morphological erosion of one zone layer.
    LIMITATIONS: geometric only (no current density or resistance solve); it reports the radius r at which the
    eroded plane first separates the source group from the load group, so "neck ~= 2r" is the narrowest
    copper width along the best path, quantised to 0.05 mm; the copper within 1.2 mm of each source/load via is
    kept un-eroded so that thermal spokes do not end the test early; antipads are included as they were filled;
    other layers in parallel (tracks, other planes) are ignored. It is not a PDN, IR-drop or thermal qualification.
"""
import sys, os, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom
from shapely.geometry import Point
from shapely.ops import unary_union

ap = argparse.ArgumentParser()
ap.add_argument('board'); ap.add_argument('--net', default='+3V3'); ap.add_argument('--layer', default='In2.Cu')
ap.add_argument('--src', default='L1.2'); ap.add_argument('--load', nargs='*', default=['U2.2', 'U3.16', 'C60.1', 'U17.1'])
a = ap.parse_args()
B = pcbgeom.load(a.board)
items, comp = pcbgeom.connectivity(B)
members = collections.defaultdict(list)
for i, c in enumerate(comp):
    members[c].append(i)

print('== 1. Zones')
for z in B.zones:
    per = collections.Counter(L for L, _ in z['fills'])
    area = collections.defaultdict(float)
    for L, g in z['fills']:
        area[L] += g.area
    print(' zone %s name=%-10s net=%-6s keepout=%-5s layers=%s fills=%s' % (
        z['uuid'][:8], z['name'] or '-', z['net'] or '-', z['keepout'], ','.join(z['layers']),
        ', '.join('%s:%d/%.1fmm2' % (L, per[L], area[L]) for L in per) or 'none'))

print('\n== 2. Fill islands (electrical connectivity)')
iso = flo = 0
for i, it in enumerate(items):
    if it.kind != 'fill':
        continue
    mem = [items[j] for j in members[comp[i]] if j != i]
    pads = [m.label for m in mem if m.kind == 'pad']
    other = [m for m in mem if m.kind in ('track', 'via', 'arc')]
    status = 'OK' if pads else ('FLOATING' if (other or any(m.kind == 'fill' for m in mem)) else 'ISOLATED')
    iso += status == 'ISOLATED'; flo += status == 'FLOATING'
    rp = it.geom.representative_point()
    if status != 'OK' or it.geom.area < 5:
        print(' %-8s %s %-7s area %8.2f mm2 at (%.2f, %.2f) pads=%d vias/tracks=%d' % (
            status, it.label, it.net, it.geom.area, rp.x, rp.y, len(pads), len(other)))
nfill = sum(1 for it in items if it.kind == 'fill')
print(' fill islands total %d, ISOLATED %d, FLOATING %d (others OK and listed only if < 5 mm2)' % (nfill, iso, flo))

print('\n== 3. Missing links per net (pad groups - 1)')
groups = collections.defaultdict(lambda: collections.defaultdict(list))
for i, it in enumerate(items):
    if it.kind == 'pad' and it.net:
        groups[it.net][comp[i]].append(it.label)
rep = sorted(((len(g) - 1, n, g) for n, g in groups.items() if len(g) > 1), key=lambda r: (-r[0], r[1]))
print(' MISSING LINKS TOTAL %d in %d nets' % (sum(r[0] for r in rep), len(rep)))
for n_, net, g in rep:
    print('  %-14s %3d  %s' % (net, n_, ' | '.join(','.join(sorted(x)[:2]) for x in list(g.values())[:4])))

print('\n== 4. Plane bottleneck %s on %s (see LIMITATIONS in the header)' % (a.net, a.layer))
P = unary_union([g for z in B.zones if z['net'] == a.net for L, g in z['fills'] if L == a.layer])
vias = [v for v in B.vias if v.net == a.net and a.layer in v.layers]

def anchor(refpad):
    p = next(p for p in B.pads if p.label == refpad)
    cand = sorted(vias, key=lambda v: v.geom.centroid.distance(p.geom.centroid))
    # only vias electrically joined to that pad
    pi = items.index(p)
    return [v.geom.centroid for v in cand if comp[items.index(v)] == comp[pi]][:3]

S = anchor(a.src)
for ld in a.load:
    Lv = anchor(ld)
    if not S or not Lv:
        print('  %s -> %s : no joined via on %s' % (a.src, ld, a.layer)); continue
    keep = unary_union([q.buffer(1.2) for q in S + Lv])
    r = 0.0; last = None
    while r < 6:
        E = unary_union([P.buffer(-r), keep])
        parts = list(E.geoms) if hasattr(E, 'geoms') else [E]
        idx = lambda q: next((k for k, g in enumerate(parts) if g.distance(q) < 1e-6), None)
        ok = any(idx(s) is not None and idx(s) == idx(l) for s in S for l in Lv)
        if not ok:
            break
        last = r; r += 0.05
    print('  %s -> %-6s : connected up to r=%.2f mm -> narrowest plane width on best path ~%.2f mm' % (
        a.src, ld, last or 0, 2 * (last or 0)))
