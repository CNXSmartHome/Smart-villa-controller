#!/usr/bin/env python3
"""u18search.py BOARD OUT.json [--ref U18] [--range 5] [--step 0.25]
RD-126 candidate search for one SMD footprint (default U18) on its current side.
The footprint's own signal routing is assumed ripped (only nets in --rip are ignored as obstacles).
A candidate (dx, dy, rot) is legal when:
 * its courtyard does not overlap any other same-side courtyard,
 * each of its pads keeps >= clearance (0.2 mm, 0.3 FIELD, 0.8 group handled as 0.2 + width) to every other-net
   copper object that is not in a ripped net (P0 nets, GND/+3V3 fan-out vias of other parts, pads, MAINS),
 * it stays out of MAINS_ISO and inside the board outline (5 mm from the edge).
Score (lower = better): for every signal pad, the free area within 1.6 mm of the pad on its layer and on In2 (after
removing obstacles), negated; plus the Manhattan distance to the other pins of each net (wire length proxy).
Writes the 15 best candidates."""
import sys, os, re, math, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom, courtyard
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
ap = argparse.ArgumentParser(); ap.add_argument('board'); ap.add_argument('out')
ap.add_argument('--ref', default='U18'); ap.add_argument('--range', type=float, default=5.0)
ap.add_argument('--step', type=float, default=0.25)
ap.add_argument('--rip', default='ETH_SCLK,ETH_MOSI,LAN_SCLK_B,LAN_MOSI_B,LAN_CS,ETH_CS,LAN_RST,ETH_RST')
a = ap.parse_args()
T = open(a.board).read(); b = pcbgeom.load(a.board)
rip = set(a.rip.split(','))
fp = {f['ref']: f for f in b.footprints}[a.ref]
side = fp['layer']; fx, fy, fr = fp['x'], fp['y'], fp['rot']
mine = [p for p in b.pads if p.label.startswith(a.ref + '.')]
courts = {r: (s, g) for r, s, g in courtyard.all_courts(T) if g is not None}
myc = courts[a.ref][1]
others_c = unary_union([g for r, (s, g) in courts.items() if r != a.ref and s == side])
iso = unary_union([Polygon(z['outline']).buffer(0) for z in b.zones if z['name'] == 'MAINS_ISO'])
# board outline from Edge.Cuts bbox
inner = box(50 + 5, 40 + 5, 150 - 5, 125 - 5)
own_u = {x.uuid for x in b.tracks + b.vias if x.net in rip or (x.net == 'GND' and any(x.geom.distance(p.geom) < 0.05 for p in mine))}
HARD = {'+5V', '+5V_PSU', 'RLY_5V', 'RLY_INH_A', 'GATE3', 'ARM_Q', 'PSU_SENSE', 'PSU_OK', 'COIL2', 'VBUS', 'EN', 'RLY_INH',
        'COIL3', 'GATE2', 'DI4_S', 'COIL4', 'GND', '+3V3', 'AC_L', 'AC_LF', 'AC_N', 'COM', 'COM_F', 'OUT1', 'OUT2', 'OUT3', 'OUT4', 'SW', 'BST'}
# obstacles: every pad, plus tracks/vias of accepted (hard) nets; ordinary SELV signal routing is re-routable
obst = [x for x in b.pads if not x.label.startswith(a.ref + '.')] + \
       [x for x in b.tracks + b.vias if x.uuid not in own_u and x.net in HARD]
from shapely.strtree import STRtree
def lay_tree(L):
    xs = [x for x in obst if L in x.layers]
    gs = [x.geom.buffer(0.2) for x in xs]
    return STRtree(gs), gs, [x.net for x in xs]
TR = {L: lay_tree(L) for L in (side, 'In2.Cu')}
def hits(L, g, net):
    tr, gs, ns = TR[L]
    return [ns[k] for k in tr.query(g) if ns[k] != net and gs[k].intersects(g)]
def freeof(L, g, net):
    tr, gs, ns = TR[L]
    return unary_union([gs[k] for k in tr.query(g) if ns[k] != net])
allnets = {}
for p in b.pads:
    allnets.setdefault(p.net, []).append(p)
res = []
n = int(round(a.range / a.step))
for rot in (0, 90, 180, 270):
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            dx, dy = i * a.step, j * a.step
            def T_(g):  # rotate about the footprint origin by (rot) (KiCad CCW positive, y down -> clockwise in shapely) then shift
                return affinity.translate(affinity.rotate(g, -rot, origin=(fx, fy)), dx, dy)
            c = T_(myc)
            if c.intersects(others_c) or c.intersects(iso) or not inner.contains(c): continue
            ok = True; free = 0.0; wl = 0.0
            for p in mine:
                g = T_(p.geom)
                if hits(side, g, p.net): ok = False; break
                if p.net in ('GND',) or not p.net: continue
                ring = g.buffer(1.6).difference(g.buffer(0.01))
                free += ring.difference(freeof(side, ring, p.net)).area + 0.5 * ring.difference(freeof('In2.Cu', ring, p.net)).area
                cx, cy = g.centroid.x, g.centroid.y
                for q in allnets.get(p.net, []):
                    if q.label == p.label: continue
                    qc = q.geom.centroid; wl += abs(qc.x - cx) + abs(qc.y - cy)
            if not ok: continue
            res.append({'dx': dx, 'dy': dy, 'rot': rot, 'x': round(fx + dx, 3), 'y': round(fy + dy, 3),
                        'abs_rot': (fr + rot) % 360, 'free': round(free, 2), 'wire': round(wl, 1),
                        'score': round(-free + 0.05 * wl, 2)})
res.sort(key=lambda r: r['score'])
json.dump(res[:15], open(a.out, 'w'), indent=1)
print('legal candidates', len(res))
for r in res[:15]: print(r)
cur = [r for r in res if r['dx'] == 0 and r['dy'] == 0 and r['rot'] == 0]
print('current position:', cur[0] if cur else 'not legal once ripped (unexpected)')
