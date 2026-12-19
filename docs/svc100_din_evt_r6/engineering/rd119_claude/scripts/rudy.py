#!/usr/bin/env python3
"""rudy.py BOARD [png] : RUDY routing-demand map (Spindler & Johannes 2007) on a 1 mm grid for SELV signal nets
(GND/+3V3 excluded: plane fanout; MAINS excluded). Demand per cell = sum over nets of (w+h)/(w*h) * width_factor,
capacity per cell = routable track pitches on the two signal layers minus blocked area (pads, MAINS_ISO).
Reports total HPWL, peak and p95 demand/capacity, cells over 100 %."""
import sys, os, collections, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, pcbgeom, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
MAINS = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
WIDE = {'+5V': 0.8 / 0.4, '+5V_PSU': 2.0, 'RLY_5V': 2.0, 'LAN_3V3': 1.0, 'VBUS': 1.0}
def run(path, png=None):
    b = pcbgeom.load(path)
    x0, y0, x1, y1 = 50, 74, 150, 125; nx, ny = x1 - x0, y1 - y0
    D = np.zeros((ny, nx))
    pins = collections.defaultdict(list)
    for p in b.pads:
        if p.net and p.net not in MAINS and p.net not in ('GND', '+3V3'): pins[p.net].append(p.geom.centroid)
    hp = 0
    for n, ps in pins.items():
        if len(ps) < 2: continue
        xs = [q.x for q in ps]; ys = [q.y for q in ps]
        w = max(max(xs) - min(xs), 1.0); h = max(max(ys) - min(ys), 1.0); hp += w + h
        d = (w + h) / (w * h) * WIDE.get(n, 1.0) * 0.4      # 0.4 mm pitch per track
        i0, i1 = int(min(xs) - x0), int(math.ceil(max(xs) - x0)); j0, j1 = int(min(ys) - y0), int(math.ceil(max(ys) - y0))
        D[max(j0, 0):min(j1, ny), max(i0, 0):min(i1, nx)] += d
    xx, yy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
    iso = unary_union([Polygon(z['outline']) for z in b.zones if z['name'] == 'MAINS_ISO'])
    blockedF = unary_union([p.geom.buffer(.2) for p in b.pads if 'F.Cu' in p.layers])
    blockedB = unary_union([p.geom.buffer(.2) for p in b.pads if 'B.Cu' in p.layers])
    C = 2.0 - shapely.intersects_xy(blockedF, xx, yy) * 1.0 - shapely.intersects_xy(blockedB, xx, yy) * 1.0
    C[shapely.intersects_xy(iso, xx, yy)] = 0
    C = np.maximum(C, 0.25)
    U = np.where(shapely.intersects_xy(iso, xx, yy), 0, D / C)
    sel = U[U > 0]
    res = dict(hpwl=round(hp), peak=round(float(U.max()), 2), p95=round(float(np.percentile(sel, 95)), 2), over100=int((U > 1).sum()), over150=int((U > 1.5).sum()))
    if png:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(12, 6.5)); im = ax.imshow(U, extent=(x0, x1, y1, y0), cmap='inferno', vmin=0, vmax=2)
        plt.colorbar(im, ax=ax, label='RUDY demand / capacity'); ax.set_title(os.path.basename(path) + ' ' + str(res)); plt.tight_layout(); plt.savefig(png, dpi=70)
    return res
if __name__ == '__main__': print(run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))
