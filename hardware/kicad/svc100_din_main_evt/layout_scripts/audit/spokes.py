#!/usr/bin/env python3
"""spokes.py — pads of NET on outer layers whose thermal connection to the outer-layer zone fill has fewer than
2 spokes into a NON-isolated fill island (+ attached same-net tracks) — KiCad starved_thermal, including the
'spokes connected to isolated island' case. Uses the fill KiCad saved in the board (refill first).
usage: python3 spokes.py board.kicad_pcb [NET]"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom
B = pcbgeom.load(sys.argv[1]); NET = sys.argv[2] if len(sys.argv) > 2 else 'GND'
items, comp = pcbgeom.connectivity(B)
members = collections.defaultdict(list)
for i, c in enumerate(comp): members[c].append(i)
fills = [(i, it) for i, it in enumerate(items) if it.kind == 'fill' and it.net == NET and it.layers[0] in ('F.Cu', 'B.Cu')]
padidx = {id(it): i for i, it in enumerate(items) if it.kind == 'pad'}
for L in ('F.Cu', 'B.Cu'):
    tr = [t.geom for t in B.tracks if t.net == NET and t.layers[0] == L]
    for p in B.pads:
        if p.net != NET or L not in p.layers: continue
        P = p.geom; ring = P.buffer(0.05, join_style=2).difference(P)
        near = [(i, f) for i, f in fills if f.layers[0] == L and f.geom.intersects(ring)]
        if not near: continue
        if any(f.geom.buffer(0.01).contains(P) for _, f in near): continue
        good = bad = 0
        for i, f in near:
            sp = f.geom.intersection(ring); n = len(sp.geoms) if hasattr(sp, 'geoms') else (0 if sp.is_empty else 1)
            # island anchored by any copper that touches it directly, other than this pad?
            own = any(o is not p and o.net == NET and L in o.layers and o.geom.intersects(f.geom)
                      for o in B.pads + B.tracks + B.vias)
            if own: good += n
            else: bad += n
        nt = sum(1 for g in tr if g.intersects(P))
        if good + nt < int(os.environ.get("SPOKE_MIN","2")):
            c = P.centroid
            print('%s %s spokes_ok=%d spokes_to_isolated=%d tracks=%d at (%.2f, %.2f)' % (p.label, L, good, bad, nt, c.x, c.y))
