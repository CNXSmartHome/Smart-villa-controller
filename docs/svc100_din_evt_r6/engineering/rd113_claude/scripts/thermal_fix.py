"""thermal_fix.py FILLED.kicad_pcb OUT.kicad_pcb REF:PAD:LAYER ... : for each starved GND THT pad, add up to 2 short
0.4 mm GND stubs on that layer from the pad centre into the existing GND fill, clear (0.2 mm, 0.3 mm FIELD) of other-net copper."""
import sys, math, uuid
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import pcbgeom
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
FIELD = {'+5V_FIELD','485A','485B','DI1_T','DI2_T','DI3_T','DI4_T','PLS_T','RS_A','RS_B'}
b = pcbgeom.load(sys.argv[1]); t = open(sys.argv[1]).read(); add = []
for spec in sys.argv[3:]:
    lab, L = spec.rsplit(':', 1)
    p = [x for x in b.pads if x.label == lab][0]; c = p.geom.centroid
    fill = unary_union([g for z in b.zones if z['net'] == 'GND' for (lay, g) in z['fills'] if lay == L])
    others = [o for o in b.pads + b.tracks + b.vias if o.net != 'GND' and L in o.layers]
    r0 = math.sqrt(p.geom.area / math.pi); got = []
    for ang in range(0, 360, 10):
        for ext in (0.5, 0.8, 1.1, 1.5):
            e = (c.x + (r0 + ext) * math.cos(math.radians(ang)), c.y + (r0 + ext) * math.sin(math.radians(ang)))
            g = LineString([(c.x, c.y), e]).buffer(0.2)
            if any(o.geom.distance(g) < (0.3 if o.net in FIELD else 0.2) + 0.01 for o in others): break
            tip = Point(e).buffer(0.2)
            if fill.contains(tip) and fill.intersection(tip).area > 0.9 * tip.area:
                if all(abs(((ang - a + 180) % 360) - 180) > 60 for a, _ in got): got.append((ang, e))
                break
        if len(got) >= 2: break
    for ang, e in got:
        add.append('\t(segment\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n\t\t(width 0.4)\n\t\t(layer "%s")\n\t\t(net "GND")\n\t\t(uuid "%s")\n\t)\n' % (c.x, c.y, e[0], e[1], L, uuid.uuid4()))
    print(spec, 'stubs', [(a, tuple(round(v, 3) for v in e)) for a, e in got])
i = t.find('\n\t(zone') + 1; t = t[:i] + ''.join(add) + t[i:]
open(sys.argv[2], 'w').write(t)
