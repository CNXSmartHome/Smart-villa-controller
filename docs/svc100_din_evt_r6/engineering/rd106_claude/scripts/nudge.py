"""nudge.py IN OUT x,y [x,y ...] : move the via at x,y (and the ends of same-net tracks that meet it) to the nearest
position (<=0.6 mm) where via and edited tracks keep 0.2 mm (0.3 mm to FIELD) from other-net copper and 0.25 mm via-via."""
import sys, re, math
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import pcbgeom
from shapely.geometry import Point, LineString
FIELD = {'+5V_FIELD','485A','485B','DI1_T','DI2_T','DI3_T','DI4_T','PLS_T','RS_A','RS_B'}
src, dst = sys.argv[1], sys.argv[2]; t = open(src).read()
for xy in sys.argv[3:]:
    X, Y = map(float, xy.split(','))
    b = pcbgeom.load_text(t) if hasattr(pcbgeom, 'load_text') else None
    open('/tmp/_n.kicad_pcb', 'w').write(t); b = pcbgeom.load('/tmp/_n.kicad_pcb')
    v = min(b.vias, key=lambda v: v.geom.centroid.distance(Point(X, Y)))
    c0 = v.geom.centroid; R = math.sqrt(v.geom.area / math.pi)
    tr = [s for s in b.tracks if s.net == v.net and re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', s.raw)]
    ends = []
    for s in tr:
        st = tuple(map(float, re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', s.raw).groups())); en = tuple(map(float, re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', s.raw).groups()))
        w = float(re.search(r'\(width ([-\d.]+)\)', s.raw).group(1))
        if math.dist(st, (c0.x, c0.y)) < 1e-3: ends.append((s, 'start', en, w))
        elif math.dist(en, (c0.x, c0.y)) < 1e-3: ends.append((s, 'end', st, w))
    others = [o for o in b.pads + b.tracks + b.vias if o.net != v.net]
    ovias = [o for o in b.vias if o is not v]
    best = None
    for r in [k * 0.025 for k in range(1, 25)]:
        for a in range(0, 360, 15):
            P = Point(c0.x + r * math.cos(math.radians(a)), c0.y + r * math.sin(math.radians(a)))
            vg = P.buffer(R, 24); ok = True
            for o in others:
                need = 0.3 if o.net in FIELD else 0.2
                if o.geom.distance(vg) < need + 0.005: ok = False; break
            if ok and any(o.geom.centroid.distance(P) < R + math.sqrt(o.geom.area / math.pi) + 0.25 for o in ovias): ok = False
            if ok:
                for s, which, far, w in ends:
                    g = LineString([far, (P.x, P.y)]).buffer(w / 2)
                    for o in others:
                        if set(o.layers) & set(s.layers) and o.geom.distance(g) < (0.3 if o.net in FIELD else 0.2) + 0.005: ok = False; break
                    if not ok: break
            if ok: best = P; break
        if best: break
    if not best: print('no nudge for', xy); continue
    nx, ny = round(best.x, 4), round(best.y, 4)
    t = t.replace(v.raw, re.sub(r'\(at [-\d.]+ [-\d.]+\)', '(at %s %s)' % (nx, ny), v.raw, 1))
    for s, which, far, w in ends:
        t = t.replace(s.raw, re.sub(r'\(%s [-\d.]+ [-\d.]+\)' % which, '(%s %s %s)' % (which, nx, ny), s.raw, 1))
    print('moved via', xy, '->', nx, ny, 'tracks', len(ends))
open(dst, 'w').write(t)
