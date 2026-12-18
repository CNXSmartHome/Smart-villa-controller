"""opens.py BOARD [png] : list open connections (nearest item pair between each non-main component and the rest) using
pcbgeom connectivity incl. zone fills (board must be refilled natively); optional overview plot with red ratsnest lines."""
import sys, collections
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import pcbgeom
from shapely.ops import nearest_points, unary_union
b = pcbgeom.load(sys.argv[1]); items, comp = pcbgeom.connectivity(b)
by = collections.defaultdict(list)
for i, it in enumerate(items): by[it.net].append(i)
opens = []
for net, idx in by.items():
    if not net: continue
    pads = [i for i in idx if items[i].kind == 'pad']
    cs = collections.Counter(comp[i] for i in pads)
    if len(cs) < 2: continue
    groups = collections.defaultdict(list)
    for i in idx: groups[comp[i]].append(i)
    main = cs.most_common(1)[0][0]
    for c in cs:
        if c == main: continue
        A = unary_union([items[i].geom for i in groups[c]]); B = unary_union([items[i].geom for j, g in groups.items() if j != c for i in g])
        p, q = nearest_points(A, B)
        la = sorted({items[i].label for i in groups[c] if items[i].kind == 'pad'})
        opens.append((net, la, (round(p.x, 2), round(p.y, 2)), (round(q.x, 2), round(q.y, 2)), round(p.distance(q), 2)))
print('OPEN', len(opens))
for o in sorted(opens): print(' %-10s %-28s %s -> %s  %.2f mm' % (o[0], ','.join(o[1])[:28], o[2], o[3], o[4]))
if len(sys.argv) > 2:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(24, 20))
    def draw(g, **k):
        for x in (g.geoms if hasattr(g, 'geoms') else [g]):
            if x.geom_type == 'Polygon': ax.fill(*x.exterior.xy, **k)
    for t in b.tracks: draw(t.geom, color={'F.Cu': '#d62828', 'B.Cu': '#1d6fd6'}.get(t.layers[0], '#999'), alpha=.35, lw=0)
    for v in b.vias: draw(v.geom, color='#2a9d2a', alpha=.6, lw=0)
    for p in b.pads: draw(p.geom, color='#c9a227', alpha=.6, lw=0)
    for f in b.footprints: ax.text(f['x'], f['y'], f['ref'], fontsize=6, ha='center', color='#333')
    for o in opens:
        ax.plot([o[2][0], o[3][0]], [o[2][1], o[3][1]], 'm-', lw=2); ax.text(o[2][0], o[2][1], o[0], fontsize=8, color='m', weight='bold')
    ax.set_xlim(60, 150); ax.set_ylim(125, 70); ax.set_aspect('equal'); ax.grid(alpha=.2)
    plt.tight_layout(); plt.savefig(sys.argv[2], dpi=70)
