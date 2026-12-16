#!/usr/bin/env python3
"""taps.py — add a short stub + through via (0.6/0.3) from listed SMD pads of NET to its inner plane.
usage: python3 taps.py in.kicad_pcb out.kicad_pcb NET [--w 0.4] [--cl 0.25] REF.PAD[:nvias] ...
Each via: >= cl from other-net copper on F.Cu/B.Cu, not in or touching any SMD pad, >= 0.25 mm from holes,
>= 0.5 mm outside the MAINS_ISO rule area. Native KiCad DRC is still the acceptance check."""
import sys, os, math, uuid, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('net')
ap.add_argument('pads', nargs='+'); ap.add_argument('--w', type=float, default=0.4); ap.add_argument('--cl', type=float, default=0.25)
a = ap.parse_args(); NET = a.net
B = pcbgeom.load(a.src); t = B.text
O = {L: unary_union([i.geom for i in B.pads + B.tracks + B.vias if i.net != NET and L in i.layers]) for L in ('F.Cu', 'B.Cu')}
smd = unary_union([p.geom for p in B.pads if len(p.layers) < 3])
holes = unary_union([v.geom for v in B.vias] + [p.geom for p in B.pads if len(p.layers) >= 3])
ISO = unary_union([Polygon(z['outline']).buffer(0) for z in B.zones if z['name'].startswith('MAINS_ISO')])
add = ''
for spec in a.pads:
    rp, _, nv = spec.partition(':'); nv = int(nv or 1)
    p = next(q for q in B.pads if q.label == rp)
    L = 'F.Cu' if 'F.Cu' in p.layers else 'B.Cu'
    c = p.geom.centroid; got = 0
    for ext in (0.55, 0.8, 1.1, 1.5, 2.0, 2.6, 3.2, 4.0):
        for ang in range(0, 360, 15):
            if got >= nv: break
            ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            far = LineString([(c.x, c.y), (c.x + ux * 20, c.y + uy * 20)]).difference(p.geom)
            e = c.distance(Point(far.coords[0])) if not far.is_empty else 0
            vx, vy = round(c.x + ux * (e + ext), 3), round(c.y + uy * (e + ext), 3)
            V = Point(vx, vy).buffer(0.3); S = LineString([(c.x, c.y), (vx, vy)]).buffer(a.w / 2)
            if any(V.buffer(a.cl).intersects(O[l]) for l in O) or S.buffer(a.cl).intersects(O[L]): continue
            if V.buffer(0.25).intersects(holes) or V.intersects(smd) or V.buffer(0.5).intersects(ISO): continue
            add += '\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (round(c.x, 4), round(c.y, 4), vx, vy, a.w, L, NET, uuid.uuid4())
            add += '\t(via\n\t\t(at %g %g)\n\t\t(size 0.6)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (vx, vy, NET, uuid.uuid4())
            holes = holes.union(V); O = {l: O[l].union(V) if l != L else O[l] for l in O}
            print(rp, L, 'via', vx, vy); got += 1
    if got < nv: print(rp, 'ONLY %d/%d' % (got, nv))
t = t.rstrip(); open(a.dst, 'w', encoding='utf-8').write(t[:-1] + add + ')\n')
