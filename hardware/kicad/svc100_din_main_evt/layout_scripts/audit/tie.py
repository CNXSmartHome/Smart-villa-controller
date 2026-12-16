#!/usr/bin/env python3
"""tie.py — connect listed pads of NET on LAYER to the nearest same-net via or pad with one straight stub
(w 0.3) that keeps >= cl from other-net copper on that layer. usage: tie.py in out NET cl REF.PAD@LAYER ..."""
import sys, os, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom
from shapely.geometry import LineString
from shapely.ops import unary_union
src, dst, NET, cl = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
B = pcbgeom.load(src); add = ''
for spec in sys.argv[5:]:
    lab, L = spec.split('@')
    near = None
    if '~' in lab:
        lab, xy = lab.split('~'); near = tuple(map(float, xy.split(',')))
    cand_p = [q for q in B.pads if q.label == lab]
    p = min(cand_p, key=lambda q: q.geom.centroid.distance(__import__('shapely.geometry').geometry.Point(near))) if near else cand_p[0]
    c = p.geom.centroid
    O = unary_union([i.geom for i in B.pads + B.tracks + B.vias if i.net != NET and L in i.layers])
    cands = [i for i in B.vias + B.pads if i.net == NET and L in i.layers and i is not p and not (i.kind == 'pad' and i.label.split('.')[0] == lab.split('.')[0] and i.label == lab)]
    cands.sort(key=lambda i: i.geom.centroid.distance(c))
    done = False
    for i in cands[:40]:
        e = i.geom.centroid
        if e.distance(c) > float(os.environ.get('TIE_MAX', '6')): break
        S = LineString([(c.x, c.y), (e.x, e.y)])
        if S.buffer(0.15).distance(O) >= cl:
            add += '\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width 0.3)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (round(c.x, 4), round(c.y, 4), round(e.x, 4), round(e.y, 4), L, NET, uuid.uuid4())
            print(lab, L, '->', i.label, round(S.length, 2)); done = True; break
    if not done:
        print(lab, L, 'NO TIE')
t = B.text.rstrip(); open(dst, 'w', encoding='utf-8').write(t[:-1] + add + ')\n')
