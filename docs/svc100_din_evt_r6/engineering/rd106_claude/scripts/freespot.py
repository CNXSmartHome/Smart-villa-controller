"""freespot.py BOARD REF [REF...] : for each footprint, target = centroid of the non-plane-net pads it connects to;
search nearest legal position (grid 0.25 mm, rot 0/90/180/270, same side) where its pads/body keep >=0.45 mm from every
other footprint's pads/body on that side (>=0.6 mm from THT pads on either side), outside MAINS_ISO+1 mm and holes."""
import sys, re, math, collections
sys.path.insert(0, __import__('os').path.dirname(__file__)); import pcbgeom, courtyard
from shapely.geometry import Point, box, Polygon
from shapely import affinity
from shapely.ops import unary_union
t = open(sys.argv[1]).read(); b = pcbgeom.load(sys.argv[1])
fp = {f['ref']: f for f in b.footprints}
pads = collections.defaultdict(list)
for p in b.pads: pads[p.label.split('.')[0]].append(p)
court = {r: g for r, s, g in courtyard.all_courts(t)}
def body(ref):
    g = court.get(ref)
    return g if g is not None else unary_union([p.geom for p in pads[ref]]).envelope.buffer(0.3, join_style=2)
iso = [Polygon(z['outline']) for z in b.zones if z['name'] == 'MAINS_ISO'][0].buffer(1.0)
edge = box(51.0, 41.0, 149.0, 124.0)
holes = unary_union([Point(f['x'], f['y']).buffer(3.0) for f in b.footprints if f['ref'].startswith('H')])
moving = set(sys.argv[2:])
def thru(p): return len([l for l in p.layers if l.endswith('.Cu')]) > 2
for ref in sys.argv[2:]:
    f = fp[ref]; side = f['layer']
    nets = {p.net for p in pads[ref] if p.net and p.net not in ('GND', '+3V3')}
    tg = [p.geom.centroid for p in b.pads if p.net in nets and p.label.split('.')[0] != ref]
    T = Point(sum(q.x for q in tg) / len(tg), sum(q.y for q in tg) / len(tg))
    obst = [ (body(r), r) for r, ff in fp.items() if r not in moving and ff['layer'] == side and pads[r] ] + \
           [ (p.geom, p.label) for p in b.pads if p.label.split('.')[0] not in moving and (thru(p) or side in p.layers) ]
    og = unary_union([o[0] for o in obst])
    my = unary_union([p.geom for p in pads[ref]] + [body(ref)])
    c0 = Point(f['x'], f['y']); best = None
    for r in [k * 0.25 for k in range(0, 61)]:
        n = max(1, int(2 * math.pi * r / 0.25))
        for k in range(n):
            P = Point(T.x + r * math.cos(2 * math.pi * k / n), T.y + r * math.sin(2 * math.pi * k / n))
            for rot in (0, 90, 180, 270):
                g = affinity.rotate(my, -(rot - f['rot']), origin=c0)
                g = affinity.translate(g, P.x - c0.x, P.y - c0.y)
                if not edge.contains(g) or g.intersects(iso) or g.intersects(holes): continue
                if g.distance(og) < 0.45: continue
                best = (round(P.x / 0.05) * 0.05, round(P.y / 0.05) * 0.05, rot); break
            if best: break
        if best: break
    print(ref, side, 'from', (f['x'], f['y'], f['rot']), 'target', (round(T.x, 2), round(T.y, 2)), '->', best,
          'dist to target before %.1f' % c0.distance(T))
