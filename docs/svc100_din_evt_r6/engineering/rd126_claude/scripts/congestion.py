#!/usr/bin/env python3
"""congestion.py BOARD OUT_PREFIX : RD-118 measured congestion of the routed board (not an estimate of demand).
For 4 x 4 mm cells over the SELV area: occupancy of F.Cu and B.Cu = area of (other copper + 0.2 mm clearance) / cell area,
counting pads, tracks, vias; MAINS_ISO cells are excluded. Open links (pcbgeom.connectivity) are drawn on top.
Writes OUT_PREFIX.png and OUT_PREFIX.txt (top cells with the footprints inside them)."""
import sys, os, math, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, pcbgeom
from shapely.geometry import box, Polygon, LineString
from shapely.ops import unary_union, nearest_points
b = pcbgeom.load(sys.argv[1]); pre = sys.argv[2]
X0, Y0, X1, Y1, S = 66, 76, 146, 124, 4.0
iso = unary_union([Polygon(z['outline']).buffer(0) for z in b.zones if z['name'] == 'MAINS_ISO'])
occ = {}
lay = {L: unary_union([x.geom.buffer(.2) for x in b.pads + b.tracks + b.vias if L in x.layers]) for L in ('F.Cu', 'B.Cu')}
nx, ny = int((X1 - X0) / S), int((Y1 - Y0) / S)
U = np.full((ny, nx), np.nan)
for j in range(ny):
    for i in range(nx):
        c = box(X0 + i * S, Y0 + j * S, X0 + (i + 1) * S, Y0 + (j + 1) * S)
        if c.intersection(iso).area > .5 * c.area: continue
        U[j, i] = np.mean([lay[L].intersection(c).area / c.area for L in lay])
# open links
items, comp = pcbgeom.connectivity(b)
by = collections.defaultdict(list)
for k, it in enumerate(items): by[it.net].append(k)
links = []
for net, idx in by.items():
    if net in ('GND',) or not net: continue
    g = collections.defaultdict(list)
    for k in idx: g[comp[k]].append(k)
    pc = [c for c, ks in g.items() if any(items[k].kind == 'pad' for k in ks)]
    if len(pc) < 2: continue
    pc.sort(key=lambda c: -len(g[c]))
    main = unary_union([items[k].geom for k in g[pc[0]]])
    for c in pc[1:]:
        p, q = nearest_points(unary_union([items[k].geom for k in g[c]]), main)
        links.append((net, p, q))
fps = b.footprints
rows = []
for j in range(ny):
    for i in range(nx):
        if np.isnan(U[j, i]): continue
        c = box(X0 + i * S, Y0 + j * S, X0 + (i + 1) * S, Y0 + (j + 1) * S)
        nl = sum(1 for n, p, q in links if LineString([p, q]).intersects(c))
        refs = sorted(f['ref'] for f in fps if c.contains(Polygon([(f['x'] - .01, f['y'] - .01), (f['x'] + .01, f['y'] - .01), (f['x'] + .01, f['y'] + .01)])))
        rows.append((U[j, i], nl, (X0 + i * S, Y0 + j * S), refs))
rows.sort(key=lambda r: (-r[1], -r[0]))
with open(pre + '.txt', 'w') as f:
    f.write('mean occupancy (F+B)/2 of SELV cells: %.2f ; cells >= 0.60: %d of %d ; open links: %d\n' % (
        np.nanmean(U), int(np.nansum(U >= .6)), int(np.sum(~np.isnan(U))), len(links)))
    f.write('cell(x0,y0) 4x4mm | occupancy | open links crossing | footprints\n')
    for u, nl, xy, refs in rows[:25]:
        f.write('(%5.0f,%5.0f) | %.2f | %d | %s\n' % (xy[0], xy[1], u, nl, ' '.join(refs)))
    f.write('\nopen links:\n')
    for n, p, q in sorted(links, key=lambda x: x[0]):
        f.write('  %-10s (%.2f,%.2f)->(%.2f,%.2f) %.2f mm\n' % (n, p.x, p.y, q.x, q.y, p.distance(q)))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(12, 7.5))
im = ax.imshow(U, extent=(X0, X1, Y1, Y0), cmap='magma', vmin=0, vmax=.8)
plt.colorbar(im, ax=ax, label='copper+clearance occupancy, mean of F.Cu/B.Cu')
for n, p, q in links: ax.plot([p.x, q.x], [p.y, q.y], color='#00e5ff', lw=1.2); ax.text(p.x, p.y, n, color='#00e5ff', fontsize=6)
for f in fps:
    if X0 <= f['x'] <= X1 and Y0 <= f['y'] <= Y1 and f['ref'][0] in 'UQKJ': ax.text(f['x'], f['y'], f['ref'], color='w', fontsize=6, ha='center')
ax.set_title(os.path.basename(sys.argv[1]) + ' measured congestion and open links'); plt.tight_layout(); plt.savefig(pre + '.png', dpi=80)
print(open(pre + '.txt').read()[:3000])
