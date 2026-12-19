"""c4_search.py BASE(C2) OUT : search C4 placement (rot 0/90/180/270, 0.05 mm grid, within 4 mm of U1 BST/SW) where
C4 courtyard overlaps no other F.Cu courtyard, C4 pads + straight BST/SW stubs keep 0.2 mm from other-net copper,
then build OUT with the shortest total BST+SW loop (AP63203: BST cap directly at BST/SW)."""
import sys, os, re, math, uuid, itertools
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import pcbgeom, courtyard
from shapely.geometry import box, LineString, Point
from shapely.ops import unary_union
src, dst = sys.argv[1:3]
import subprocess
subprocess.run([sys.executable, H + '/buck_c4.py', src, '/tmp/c4base.kicad_pcb'], check=True, capture_output=True)
T = open('/tmp/c4base.kicad_pcb').read()
# strip the stubs buck_c4 added (BST all, SW stub at y 102.35) -> we rebuild them
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
out = []; i = 0
for m in re.finditer(r'\n\t\(segment\n', T):
    pass
res = []; i = 0; pat = re.compile(r'\n\t\(segment\n')
while True:
    m = pat.search(T, i)
    if not m: res.append(T[i:]); break
    s0 = m.start() + 2; e = bal(T, s0); blk = T[s0:e]; res.append(T[i:m.start()])
    if '(net "BST")' in blk or ('(net "SW")' in blk and '(start 85.175 102.35)' in blk): pass
    else: res.append(T[m.start():e])
    i = e
T = ''.join(res)
open('/tmp/c4strip.kicad_pcb', 'w').write(T); b = pcbgeom.load('/tmp/c4strip.kicad_pcb')
courts = [(r, g) for r, s, g in courtyard.all_courts(T) if s == 'F.Cu' and r != 'C4' and g is not None]
cu = unary_union([g for r, g in courts])
bst_pin = [p for p in b.pads if p.label == 'U1.6'][0]; sw_cu = unary_union([x.geom for x in b.pads + b.tracks if x.net == 'SW' and 'F.Cu' in x.layers])
others = [x for x in b.pads + b.tracks + b.vias if x.net not in ('BST', 'SW') and 'F.Cu' in x.layers]
og = unary_union([x.geom.buffer(0.2) for x in others])
c4pads = [p for p in b.pads if p.label.startswith('C4.')]
f = [x for x in b.footprints if x['ref'] == 'C4'][0]; c0 = Point(f['x'], f['y'])
# local pad geometry relative to footprint origin (rot of base = 0)
padloc = {p.label[-1]: (p.geom, p.geom.centroid.x - f['x'], p.geom.centroid.y - f['y']) for p in c4pads}
cy = box(-1.48, -0.73, 1.48, 0.73)
from shapely import affinity
best = None
bp = bst_pin.geom.centroid
for rot in (0, 90, 180, 270):
    for dx in [k * 0.05 for k in range(-80, 81)]:
        for dy in [k * 0.05 for k in range(-80, 81)]:
            X, Y = bp.x + dx, bp.y + dy
            cg = affinity.translate(affinity.rotate(cy, -rot, origin=(0, 0)), X, Y)
            if cg.intersects(cu) and cg.intersection(cu).area > 1e-4: continue
            pg = {}
            for k, (g, lx, ly) in padloc.items():
                a = math.radians(rot); rx, ry = lx * math.cos(a) + ly * math.sin(a), -lx * math.sin(a) + ly * math.cos(a)
                pg[k] = affinity.translate(affinity.rotate(affinity.translate(g, -g.centroid.x, -g.centroid.y), -rot, origin=(0, 0)), X + rx, Y + ry)
            if pg['1'].intersects(og) or pg['2'].intersects(og): continue
            s1 = LineString([bp, pg['1'].centroid]); 
            q = sw_cu.exterior if hasattr(sw_cu, 'exterior') else sw_cu.boundary
            from shapely.ops import nearest_points
            a2, b2 = nearest_points(pg['2'].centroid, sw_cu)
            s2 = LineString([pg['2'].centroid, b2]) if not pg['2'].intersects(sw_cu) else None
            if s1.buffer(0.15).intersects(og): continue
            if s1.buffer(0.15).intersects(sw_cu.buffer(0.2)): continue
            if s2 is not None and (s2.buffer(0.3).intersects(og) or s2.buffer(0.3).intersects(unary_union([bst_pin.geom.buffer(0.2), pg['1'].buffer(0.2)]))): continue
            L = s1.length + (s2.length if s2 is not None else 0)
            if best is None or L < best[0]: best = (L, X, Y, rot, s1, s2)
print('best loop %.2f mm at (%.2f, %.2f) rot %d' % (best[0], best[1], best[2], best[3]))
L, X, Y, rot, s1, s2 = best
subprocess.run([sys.executable, H + '/movefp.py', '/tmp/c4strip.kicad_pcb', '/tmp/c4m.kicad_pcb', 'C4=%.3f,%.3f,%d' % (X, Y, rot)], check=True, capture_output=True)
T = open('/tmp/c4m.kicad_pcb').read()
seg = lambda p, q, w, n: '\t(segment\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n\t\t(width %g)\n\t\t(layer "F.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (p[0], p[1], q[0], q[1], w, n, uuid.uuid4())
new = seg(s1.coords[0], s1.coords[1], 0.3, 'BST') + (seg(s2.coords[0], s2.coords[1], 0.6, 'SW') if s2 is not None else '')
k = T.find('\n\t(zone') + 1; T = T[:k] + new + T[k:]
open(dst, 'w').write(T)
