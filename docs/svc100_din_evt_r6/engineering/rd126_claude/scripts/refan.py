#!/usr/bin/env python3
"""refan.py IN OUT REF PIN[,PIN..] --dx x0,x1 : RD-123 local fix - move the GND fan-out of the given pins of footprint REF
from the outside of the pin row to under the package body, freeing the escape lanes of the neighbouring signal pins.
For each pin: delete the GND tracks/vias that touch the pad (and dangling GND copper left behind), then place a
straight F.Cu stub (0.25 mm) from the pad centre to the first legal via spot (0.6/0.3) found along the pin row's
horizontal line with x in [x0, x1]. Legal = >=0.2 mm copper clearance to every other-net object on every layer the
via spans (through via), >=0.25 mm hole-to-hole, outside MAINS_ISO. GND connectivity is then made by the via to the
In1/In4 GND planes (verified later by native refill + DRC)."""
import sys, os, re, uuid, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('ref'); ap.add_argument('pins')
ap.add_argument('--dx', default='0.6,3.0'); a = ap.parse_args()
T = open(a.inp).read(); b = pcbgeom.load(a.inp)
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
pads = {p.label: p for p in b.pads}
x0, x1 = map(float, a.dx.split(','))
kill = set(); adds = []
iso = unary_union([Polygon(z['outline']).buffer(0) for z in b.zones if z['name'] == 'MAINS_ISO'])
for pin in a.pins.split(','):
    p = pads['%s.%s' % (a.ref, pin)]; assert p.net == 'GND', p.label
    c = p.geom.centroid
    # GND copper touching this pad (stub + via), followed one step
    touch = [x for x in b.tracks + b.vias if x.net == 'GND' and x.geom.distance(p.geom) < 0.01]
    more = [x for x in b.tracks + b.vias if x.net == 'GND' and x not in touch and any(x.geom.distance(t.geom) < 0.01 for t in touch) and x.geom.distance(p.geom) < 2.5]
    for x in touch + more: kill.add(x.uuid)
    others = [x for x in b.pads + b.tracks + b.vias if x.net != 'GND' and x.uuid not in kill]
    holes = [x.geom.centroid for x in b.vias if x.uuid not in kill] + [pp.geom.centroid for pp in b.pads if len(pp.layers) > 2]
    side = 1 if (x0 + x1) / 2 > 0 else -1
    best = None
    k = 0.0
    while abs(k) <= abs(x1 - x0) + 1e-9:
        vx = c.x + side * (abs(x0) + k); vy = c.y
        v = Point(vx, vy).buffer(0.3, 16); stub = LineString([(c.x, c.y), (vx, vy)]).buffer(0.125)
        ok = not v.intersects(iso)
        if ok:
            for o in others:
                if o.geom.distance(v) < 0.2 or ('F.Cu' in o.layers and o.geom.distance(stub) < 0.2):
                    ok = False; break
        if ok and all(Point(vx, vy).distance(h) >= 0.15 + 0.15 + 0.25 for h in holes):
            best = (vx, vy); break
        k += 0.05
    print(p.label, 'via at', best)
    if best is None: sys.exit('no legal spot for %s' % p.label)
    adds.append('\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width 0.25)\n\t\t(layer "F.Cu")\n\t\t(net "GND")\n\t\t(uuid "%s")\n\t)\n' % (round(c.x, 4), round(c.y, 4), round(best[0], 4), round(best[1], 4), uuid.uuid4()))
    adds.append('\t(via\n\t\t(at %g %g)\n\t\t(size 0.6)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "GND")\n\t\t(uuid "%s")\n\t)\n' % (round(best[0], 4), round(best[1], 4), uuid.uuid4()))
out = []; i = 0; pat = re.compile(r'\n\t\((segment|arc|via)\n')
while True:
    m = pat.search(T, i)
    if not m: out.append(T[i:]); break
    s0 = m.start() + 2; e = bal(T, s0); blk = T[s0:e]; u = re.search(r'\(uuid "([^"]+)"\)', blk)
    out.append(T[i:m.start()])
    if not (u and u.group(1) in kill): out.append(T[m.start():e])
    i = e
T = ''.join(out); k = T.find('\n\t(zone') + 1; T = T[:k] + ''.join(adds) + T[k:]
open(a.out, 'w').write(T); print('removed', len(kill), 'added', len(adds))
