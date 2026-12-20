"""reach.py BOARD OUT.png x0,y0,x1,y1 NET PADLABEL [PADLABEL2] : flood-fill of space reachable by a 0.2 mm track of NET
(clearance 0.2, FIELD 0.3) from a pad, on F/In2/B with 0.6/0.3 vias, without touching any other-net copper.
Plots reachable cells per layer (start = red, second pad = blue, overlap = purple)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom, numpy as np, shapely, collections
from shapely.geometry import box, Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
FIELD = {'+5V_FIELD','485A','485B','DI1_T','DI2_T','DI3_T','DI4_T','PLS_T','RS_A','RS_B'}
b = pcbgeom.load(sys.argv[1]); out = sys.argv[2]; x0, y0, x1, y1 = map(float, sys.argv[3].split(',')); net = sys.argv[4]; labs = sys.argv[5:]
S = 0.05; xs = np.arange(x0, x1, S); ys = np.arange(y0, y1, S); xx, yy = np.meshgrid(xs, ys)
LAYS = ['F.Cu', 'In2.Cu', 'B.Cu']; R = box(x0 - 1, y0 - 1, x1 + 1, y1 + 1)
def cl(o): return 0.3 if o.net in FIELD or net in FIELD else 0.2
hard = []; allc = []
for L in LAYS:
    g = [o.geom.buffer(cl(o) + 0.1) for o in b.pads + b.tracks + b.vias if o.net != net and L in o.layers and o.geom.intersects(R)]
    hard.append(shapely.intersects_xy(unary_union(g), xx, yy)); allc += [o for o in b.pads + b.tracks + b.vias if o.net != net and L in o.layers and o.geom.intersects(R)]
vg = unary_union([o.geom.buffer(cl(o) + 0.3) for o in b.pads + b.tracks + b.vias if o.net != net and o.geom.intersects(R)])
vok = ~shapely.intersects_xy(vg, xx, yy)
def flood(lab):
    p = [x for x in b.pads if x.label == lab][0]
    seen = np.zeros((3,) + xx.shape, bool); q = collections.deque()
    for li, L in enumerate(LAYS):
        if L in p.layers or any('*' in l for l in p.layers):
            m = shapely.intersects_xy(p.geom, xx, yy)
            for y, x in zip(*np.nonzero(m)): seen[li, y, x] = True; q.append((li, y, x))
    ny, nx = xx.shape
    while q:
        l, y, x = q.popleft()
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            X, Y = x + dx, y + dy
            if 0 <= X < nx and 0 <= Y < ny and not seen[l, Y, X] and not hard[l][Y, X]: seen[l, Y, X] = True; q.append((l, Y, X))
        if vok[y, x]:
            for m in range(3):
                if not seen[m, y, x] and not hard[m][y, x]: seen[m, y, x] = True; q.append((m, y, x))
    return seen
A = flood(labs[0]); B = flood(labs[1]) if len(labs) > 1 else None
fig, axs = plt.subplots(1, 3, figsize=(30, 30 * (y1 - y0) / (x1 - x0) / 3 + 1))
for li, ax in enumerate(axs):
    img = np.ones(xx.shape + (3,))
    img[hard[li]] = (.75, .75, .75)
    img[A[li]] = (1, .55, .55)
    if B is not None:
        img[B[li]] = (.55, .6, 1); img[A[li] & B[li]] = (.7, .3, .9)
    ax.imshow(img, extent=(x0, x1, y1, y0), interpolation='nearest')
    ax.set_title(LAYS[li]); ax.grid(alpha=.4); ax.set_xticks(np.arange(int(x0), int(x1) + 1, 1)); ax.set_yticks(np.arange(int(y0), int(y1) + 1, 1)); ax.tick_params(labelsize=6)
plt.tight_layout(); plt.savefig(out, dpi=70)
print('meet:', bool(B is not None and (A & B).any()))
