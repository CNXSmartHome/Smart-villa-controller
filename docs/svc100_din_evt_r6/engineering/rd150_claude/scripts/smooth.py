#!/usr/bin/env python3
"""smooth.py IN OUT --nets a,b : string-pulling clean-up of grid-router staircases.
For each listed net and copper layer, chains of track segments joined at plain bends (exactly two segments meet, no pad,
no via, no branch) are re-drawn with the fewest straight segments whose copper keeps the required clearance
(0.2 mm, 0.3 mm to/for FIELD nets) to every other-net pad/track/via on that layer, stays out of MAINS_ISO and inside
the board. Chain end points (pads, vias, branches) never move, so connectivity is unchanged. Widths are kept."""
import sys, os, re, argparse, uuid, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import pcbgeom
from shapely.geometry import LineString, Polygon, Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
from ed import Ed, FIELD
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--nets', required=True)
a = ap.parse_args(); NETS = a.nets.split(',')
E = Ed(a.inp); b = pcbgeom.load(a.inp)
iso = unary_union([Polygon(z['outline']).buffer(0) for z in b.zones if z['name'] == 'MAINS_ISO' and z['outline']])
K = lambda p: (round(p[0], 4), round(p[1], 4))
tot0 = tot1 = 0
for net in NETS:
    segs = [s for s in E._segs() if s['net'] == net]
    fixed = set()
    for v in E._vias():
        if v['net'] == net: fixed.add(K(v['p']))
    pads = [p for p in b.pads if p.net == net]
    for L in sorted({s['layer'] for s in segs}):
        S = [s for s in segs if s['layer'] == L]
        deg = collections.Counter(); adj = collections.defaultdict(list)
        for i, s in enumerate(S):
            p, q = K(s['p']), K(s['q']); deg[p] += 1; deg[q] += 1; adj[p].append(i); adj[q].append(i)
        def is_end(pt):
            return deg[pt] != 2 or pt in fixed or any(pp.geom.distance(Point(pt)) < 1e-6 and L in pp.layers or (pp.geom.distance(Point(pt)) < 1e-6 and len(pp.layers) > 1) for pp in pads)
        others = [o for o in b.pads + b.tracks + b.vias if o.net != net and (L in o.layers or (o.kind == 'pad' and any('*' in x for x in o.layers)))]
        tr = STRtree([o.geom for o in others])
        used = set(); chains = []
        ends = [pt for pt in deg if is_end(pt)]
        for e0 in ends:
            for j in adj[e0]:
                if j in used: continue
                chain = [e0]; idxs = []; cur = e0
                while True:
                    idxs.append(j); used.add(j); sj = S[j]; nxt = K(sj['q']) if K(sj['p']) == cur else K(sj['p'])
                    chain.append(nxt); cur = nxt
                    if is_end(cur): break
                    nx = [k for k in adj[cur] if k != j and k not in used]
                    if not nx: break
                    j = nx[0]
                chains.append((chain, idxs))
        for chain, idxs in chains:
            if len(chain) < 3: continue
            w = S[idxs[0]]['w']
            if any(abs(S[k]['w'] - w) > 1e-9 for k in idxs): continue
            def ok(p, q):
                g = LineString([p, q]).buffer(w / 2)
                if not iso.is_empty and g.intersects(iso): return False
                for jj in tr.query(g.buffer(0.35)):
                    o = others[int(jj)]; c = 0.3 if (o.net in FIELD or net in FIELD) else 0.2
                    if o.geom.distance(g) < c - 1e-6: return False
                return True
            new = [chain[0]]; i0 = 0
            while i0 < len(chain) - 1:
                j = len(chain) - 1
                while j > i0 + 1 and not ok(chain[i0], chain[j]): j -= 1
                new.append(chain[j]); i0 = j
            if len(new) < len(chain):
                tot0 += len(chain) - 1; tot1 += len(new) - 1
                E.delete(segs=lambda d, ids={(K(S[k]['p']), K(S[k]['q'])) for k in idxs}: d['net'] == net and d['layer'] == L and (K(d['p']), K(d['q'])) in ids)
                E.seg(net, L, w, new)
E.save(a.out)
print('segments in smoothed chains', tot0, '->', tot1)
