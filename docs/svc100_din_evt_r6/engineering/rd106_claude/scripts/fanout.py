#!/usr/bin/env python3
"""fanout.py BOARD.kicad_pcb OUT.json
Reference-driven plane fanout (AnthC/ESP32-EVB practice): every SMD pad on GND or +3V3 gets its own
0.6/0.3 mm via to the inner plane (In1 GND / In2 +3V3) with a short 0.3 mm stub on the pad layer.
The pass is purely geometric and conservative:
 via copper >= 0.20 mm from any other-net copper and from every pad other than its own,
 via >= 0.25 mm from other vias, hole-to-hole >= 0.30 mm,
 stub >= 0.20 mm from other-net copper,
 nothing within 0.25 mm of MAINS_ISO, and nothing within 0.6 mm of the board edge.
Only copper of the KEEP nets (MAINS + buck SW/BST) is treated as existing routing; all other SELV copper
is assumed ripped (approach B)."""
import sys, json, math, re
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pcbgeom
from shapely.geometry import Point, LineString, Polygon, box
from shapely.strtree import STRtree
from shapely.ops import unary_union

KEEP = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4','SW','BST'}
PLANE = {'GND', '+3V3'}
VIA_R, DRILL_R, STUB_W = 0.3, 0.15, 0.3
CLR, VIA_VIA, EDGE = 0.20, 0.25, 0.6
FIELD = {'+5V_FIELD','485A','485B','DI1_T','DI2_T','DI3_T','DI4_T','PLS_T','RS_A','RS_B'}

b = pcbgeom.load(sys.argv[1])
outline = box(50.0, 40.0, 150.0, 125.0).buffer(-EDGE)
iso = [Polygon(z['outline']) for z in b.zones if z['name'] == 'MAINS_ISO'][0].buffer(0.25)
obst = {'F.Cu': [], 'B.Cu': []}   # (geom, net, kind, label)
for p in b.pads:
    for L in ('F.Cu', 'B.Cu'):
        if L in p.layers: obst[L].append((p.geom, p.net, 'pad', p.label))
for t in b.tracks:
    if t.net in KEEP and t.layers[0] in obst: obst[t.layers[0]].append((t.geom, t.net, 'trk', 'keep'))
holes = []
for v in b.vias:
    if v.net in KEEP:
        for L in obst: obst[L].append((v.geom, v.net, 'via', 'keep'))
        holes.append(v.geom.centroid)
for p in b.pads:
    if len([l for l in p.layers if l.endswith('.Cu')]) > 2: holes.append(p.geom.centroid)
trees = {L: STRtree([o[0] for o in obst[L]]) for L in obst}
placed = []   # (Point, net)

def ok_via(c, net, own):
    if not outline.contains(c) or iso.intersects(c.buffer(VIA_R)): return False
    vg = c.buffer(VIA_R, 24)
    for L in obst:
        for i in trees[L].query(vg.buffer(CLR)):
            g, n, k, lab = obst[L][int(i)]
            if lab == own:
                if g.distance(c) < VIA_R + 0.10: return False   # no via-in-pad
                continue
            if k == 'pad' or n != net:
                if g.distance(vg) < (0.30 if n in FIELD else CLR) + 0.01: return False
    for q, n in placed:
        if q.distance(c) < 2 * VIA_R + VIA_VIA: return False
    for h in holes:
        if h.distance(c) < 2 * DRILL_R + 0.30 + 0.5: return False
    return True

def ok_stub(seg, layer, net, own):
    sg = seg.buffer(STUB_W / 2, 8)
    for i in trees[layer].query(sg.buffer(CLR)):
        g, n, k, lab = obst[layer][int(i)]
        if lab == own: continue
        if n != net and g.distance(sg) < (0.30 if n in FIELD else CLR) + 0.01: return False
        if k == 'pad' and n == net and g.distance(sg) < 0.05: return False
    for q, n in placed:
        if n != net and q.buffer(VIA_R).distance(sg) < CLR: return False
    return True

cands = [p for p in b.pads if p.net in PLANE and len([l for l in p.layers if l.endswith('.Cu')]) == 1]
# hardest first: small pads of multi-pin ICs, then the rest
cands.sort(key=lambda p: (not p.label.startswith(('U', 'Q', 'D')), p.geom.area))
res, fail = [], []
for p in cands:
    L = [l for l in p.layers if l.endswith('.Cu')][0]
    c0 = p.geom.centroid; done = False
    for ring in (0.40, 0.55, 0.75, 1.0, 1.3, 1.7, 2.2):
        bnd = p.geom.buffer(VIA_R + ring - 0.3 + 0.1, 16).exterior
        n = max(16, int(bnd.length / 0.2))
        pts = sorted((bnd.interpolate(k / n, normalized=True) for k in range(n)), key=lambda q: q.distance(c0))
        for c in pts:
            c = Point(round(c.x / 0.025) * 0.025, round(c.y / 0.025) * 0.025)
            if not ok_via(c, p.net, p.label): continue
            # stub from the nearest point on the pad boundary-inside to the via
            a = p.geom.exterior.interpolate(p.geom.exterior.project(c))
            a = Point(a.x + (c0.x - a.x) * 0.3, a.y + (c0.y - a.y) * 0.3)
            seg = LineString([(a.x, a.y), (c.x, c.y)])
            if not ok_stub(seg, L, p.net, p.label): continue
            placed.append((c, p.net)); obst[L].append((seg.buffer(STUB_W / 2), p.net, 'stub', p.label))
            trees[L] = STRtree([o[0] for o in obst[L]])
            res.append(dict(pad=p.label, net=p.net, layer=L, a=[round(a.x, 4), round(a.y, 4)], via=[c.x, c.y], len=round(seg.length, 3)))
            done = True; break
        if done: break
    if not done: fail.append(p.label)
json.dump(dict(fanouts=res, failed=fail), open(sys.argv[2], 'w'), indent=0)
print('pads', len(cands), 'fanned', len(res), 'failed', len(fail), fail[:40])
import statistics; print('stub len median', statistics.median(r['len'] for r in res), 'max', max(r['len'] for r in res))
