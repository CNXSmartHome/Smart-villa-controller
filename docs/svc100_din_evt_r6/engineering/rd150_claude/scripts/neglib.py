#!/usr/bin/env python3
"""negotiate.py IN OUT [--iters N] [--nets a,b] : deterministic negotiated rip-up-and-reroute (PathFinder-lite) for SVC-100.
 * Hard obstacles: other-net pads (all layers they exist on), MAINS/SW/BST/GND/+3V3 copper, MAINS_ISO (+8.5 mm around
   MAINS copper), mounting holes, board edge. Clearance 0.20 mm, 0.30 mm to/for FIELD nets.
 * Soft obstacles: other SELV nets' tracks/vias -> crossing allowed with a penalty; crossed items are ripped and their
   nets re-queued. Penalty grows per net each time it is ripped (history cost).
 * Grid 0.05 mm, layers F.Cu/B.Cu, 8-neighbour moves, vias 0.6/0.3 (0.8/0.4 for 0.8 mm power).
 * Widths: +5V/+5V_PSU/RLY_5V 0.8 mm (no neck-down); LAN_3V3/VBUS 0.4 mm; FIELD 0.3 mm; others 0.2 mm.
Writes OUT and a JSON log of every route/rip. Every new segment is exact-checked against hard obstacles."""
import sys, os, re, math, heapq, uuid, json, collections, argparse
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, shapely
import pcbgeom
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

MAINS = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
FIXEDNETS = MAINS | {'SW', 'BST', 'GND', '+3V3'}
FIXEDNETS = FIXEDNETS | {x for x in os.environ.get('NEG_FIXED', '').split(',') if x}   # RD-122: accepted blocks become hard
FIELD = {'+5V_FIELD','485A','485B','DI1_T','DI2_T','DI3_T','DI4_T','PLS_T','RS_A','RS_B'}
WIDTH = {'+5V': .8, '+5V_PSU': .8, 'RLY_5V': .8, 'LAN_3V3': .4, 'VBUS': .4}
LAYS = [x for x in os.environ.get('NEG_LAYS', 'F.Cu,B.Cu').split(',') if x]; STEP = .05
# RD-122: per-net layer limits (USB stays on F.Cu over In1 GND; 0.8 mm power stays on outer 1 oz layers)
OUTER_ONLY = {'+5V', '+5V_PSU', 'RLY_5V', 'LAN_3V3', 'VBUS', 'USB_DP', 'USB_DM'} - set(os.environ.get('NEG_INNER_OK', '').split(','))
F_ONLY = set()   # USB: F.Cu over In1 GND or B.Cu over In4 GND - identical 0.2104 mm 7628 geometry
def allowed(net, L):
    if net in F_ONLY: return L == 'F.Cu'
    if net in OUTER_ONLY: return L in ('F.Cu', 'B.Cu')
    return True
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--iters', type=int, default=120); ap.add_argument('--nets', default='')
ap.add_argument('--soft', type=float, default=0.6); ap.add_argument('--margin', type=float, default=6.0)
ap.add_argument('--width', default=''); ap.add_argument('--histinc', type=float, default=3.0); ap.add_argument('--maxtry', type=int, default=6)   # overrides e.g. "+5V_PSU@R5.1=0.3"
a = ap.parse_args() if __name__ == '__main__' else ap.parse_args(['x','y'])
T = open(a.inp).read() if __name__ == '__main__' else ''
override = {}
for kv in [x for x in a.width.split(';') if x]:
    k, v = kv.split('='); override[k] = float(v)

def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1

def load(T):
    open('/tmp/_neg.kicad_pcb', 'w').write(T); return pcbgeom.load('/tmp/_neg.kicad_pcb')

def comps(b, net):
    its = [x for x in b.pads + b.tracks + b.vias if x.net == net]
    par = list(range(len(its)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    g = [x.geom for x in its]; tr = STRtree(g)
    for k, it in enumerate(its):
        for j in tr.query(g[k]):
            j = int(j)
            if j > k and set(it.layers) & set(its[j].layers) and g[k].intersects(g[j]): par[f(k)] = f(j)
    cs = collections.defaultdict(list)
    for k, it in enumerate(its): cs[f(k)].append(it)
    return [c for c in cs.values() if any(x.kind == 'pad' for x in c)]

def opens(b, nets=None):
    out = []
    for net in sorted({p.net for p in b.pads if p.net}):
        if net in FIXEDNETS or (nets and net not in nets): continue
        cs = comps(b, net)
        if len(cs) > 1: out.append((net, cs))
    return out

holes = None
LAST = ''
HUGMASK = {}
def route(b, net, A, B, hist):
    """A*: from component A to component B. Returns (segments[(layer,(x,y),(x,y))], vias[(x,y)], ripped item uuids) or None."""
    HUGMASK.clear()
    global holes
    w = WIDTH.get(net, .3 if net in FIELD else .2)
    for k, v in override.items():
        n, lab = k.split('@') if '@' in k else (k, None)
        if n == net and (lab is None or any(x.label == lab for x in A + B)): w = v
    vs, vd = (.8, .4) if w >= .6 else (.6, .3)
    ga = unary_union([x.geom for x in A]); gb = unary_union([x.geom for x in B])
    q = ga.union(gb).bounds; m = a.margin
    x0 = max(50.6, q[0] - m); x1 = min(149.4, q[2] + m); y0 = max(40.6, q[1] - m); y1 = min(124.4, q[3] + m)
    xs = np.arange(x0, x1 + 1e-9, STEP); ys = np.arange(y0, y1 + 1e-9, STEP); xx, yy = np.meshgrid(xs, ys); ny, nx = xx.shape
    R = box(x0 - 2, y0 - 2, x1 + 2, y1 + 2)
    def clr(o): return .3 if (o.net in FIELD or net in FIELD) else .2
    hard = []; soft = []; viahard = []
    iso = unary_union([Polygon(z['outline']).buffer(0) for z in b.zones if z['name'] == 'MAINS_ISO'] +
                      [x.geom.buffer(8.5) for x in b.tracks + b.vias + b.pads if x.net in MAINS])
    if holes is None: holes = unary_union([Point(f['x'], f['y']).buffer(3.0) for f in b.footprints if f['ref'].startswith('H')])
    edge = box(50.0, 40.0, 150.0, 125.0).exterior.buffer(.5)
    neck = os.environ.get('NEG_NECK', '')   # "NET1,NET2:0.25:1.2"
    NECK_W = None; NECKZ = None
    if neck:
        nn, nw, nr = neck.split(':')
        if net in nn.split(','):
            NECK_W = float(nw); NECK_R = float(nr)
            own = unary_union([x.geom for x in A + B if x.kind == 'pad'])
            NECKZ = shapely.intersects_xy(own.buffer(NECK_R), xx, yy)
    for li, L in enumerate(LAYS):
        hs = [iso, holes, edge] + [h.buffer(.15) for h in getattr(b, 'npth', [])]; ss = []
        for x in b.pads:
            if x.net != net and L in x.layers and x.geom.intersects(R): hs.append(x.geom.buffer(clr(x)))
        for x in b.tracks + b.vias:
            if x.net == net or L not in x.layers or not x.geom.intersects(R): continue
            (hs if x.net in FIXEDNETS else ss).append(x.geom.buffer(clr(x)) if x.net in FIXEDNETS else x)
        hg = unary_union(hs)
        hard.append(shapely.intersects_xy(hg.buffer(w / 2 + .02), xx, yy))
        if NECK_W is not None:
            # RD-128 neck-down: inside NECK_R of this net's own pads the line may narrow to NECK_W (connector / fine-pitch pads)
            hn = shapely.intersects_xy(hg.buffer(NECK_W / 2 + .02), xx, yy)
            hard[-1] = np.where(NECKZ, hn, hard[-1])
        sg = np.zeros_like(hard[-1], dtype=np.float32)
        for x in ss:
            mk = shapely.intersects_xy(x.geom.buffer(clr(x) + w / 2 + .02), xx, yy)
            sg[mk] += 1.0 + hist.get(x.net, 0)
        soft.append(sg)
        # RD-122 USB: the second line of the pair is pulled to run beside the first (target W 0.36 / S 0.20 = 90.1 ohm on JLC06161H-7628)
        hug = dict(kv.split(':') for kv in os.environ.get('NEG_HUG', '').split(',') if ':' in kv)
        if net in hug:
            ref = unary_union([x.geom for x in b.tracks if x.net == hug[net] and L in x.layers])
            if not ref.is_empty:
                ring = ref.buffer(0.48).difference(ref.buffer(0.41))   # DP edge to DM centre 0.41-0.48 mm -> gap 0.23-0.30 mm at W 0.36
                HUGMASK[li] = shapely.intersects_xy(ring, xx, yy)
    # via legality: copper r=vs/2 on both layers, hole-to-hole 0.25 (+drills) to all vias/THT holes
    vh = [iso.buffer(vs / 2), holes, edge.buffer(vs / 2)] + [h.buffer(.25 + vs / 2) for h in getattr(b, 'npth', [])]
    for x in b.pads:
        if x.net != net and x.geom.intersects(R): vh.append(x.geom.buffer(clr(x) + vs / 2 + .02))
    for x in b.vias:
        if x.net != net and x.net in FIXEDNETS and x.geom.intersects(R): vh.append(x.geom.buffer(clr(x) + vs / 2 + .02))
    for x in b.tracks:
        if x.net in FIXEDNETS and x.net != net and x.geom.intersects(R): vh.append(x.geom.buffer(clr(x) + vs / 2 + .02))
    vmask = shapely.intersects_xy(unary_union(vh), xx, yy)
    vsoft = sum(soft)
    if os.environ.get('NEG_VIASOFT'):
        # RD-150: via cost uses soft items buffered by the via radius (not the track half-width), so a rip-free search
        # cannot place a via touching another net's track/via and only discover it at the exact check
        vsoft = np.zeros_like(vsoft)
        for x in b.tracks + b.vias:
            if x.net == net or x.net in FIXEDNETS or not x.geom.intersects(R): continue
            vsoft[shapely.intersects_xy(x.geom.buffer(clr(x) + vs / 2 + .02), xx, yy)] += 1.0 + hist.get(x.net, 0)
    for li, L in enumerate(LAYS):
        if not allowed(net, L): hard[li] = np.ones_like(hard[li])
    starts = []; goal = []
    for li, L in enumerate(LAYS):
        sa = unary_union([x.geom for x in A if L in x.layers]); sb = unary_union([x.geom for x in B if L in x.layers])
        s_m = shapely.intersects_xy(sa.buffer(-.02), xx, yy) if not sa.is_empty else np.zeros_like(hard[0])
        g_m = shapely.intersects_xy(sb.buffer(-.02), xx, yy) if not sb.is_empty else np.zeros_like(hard[0])
        # own copper cells are always enterable
        hard[li] = hard[li] & ~(s_m | g_m)
        for y, x in zip(*np.nonzero(s_m)): starts.append((li, y, x))
        goal.append(g_m)
    global LAST
    if not starts or not any(g_.any() for g_ in goal): LAST = 'no start/goal cells'; return None
    gpts = unary_union([x.geom for x in B]).centroid
    h = np.hypot(xx - gpts.x, yy - gpts.y) * float(os.environ.get('NEG_HW', '0.5'))
    dist = {}; prev = {}; heap = []
    for v in starts[::max(1, len(starts) // 400)]:
        dist[v] = 0.0; heapq.heappush(heap, (h[v[1], v[2]], 0.0, v))
    end = None; cnt = 0
    while heap:
        f_, g, v = heapq.heappop(heap)
        if g != dist.get(v): continue
        l, y, x = v; cnt += 1
        if goal[l][y, x]: end = v; break
        if cnt > int(os.environ.get('NEG_CAP', '900000')): break
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1),(0,0)):
            if dx == dy == 0:
                if vmask[y, x]: continue
                for m_ in range(len(LAYS)):
                    if m_ == l or hard[m_][y, x]: continue
                    u = (m_, y, x); c = 1.2 + a.soft * vsoft[y, x] * 3; ng = g + c
                    if ng < dist.get(u, 1e18): dist[u] = ng; prev[u] = v; heapq.heappush(heap, (ng + h[u[1], u[2]], ng, u))
                continue
            else:
                X, Y = x + dx, y + dy
                if not (0 <= X < nx and 0 <= Y < ny) or hard[l][Y, X]: continue
                if dx and dy and (hard[l][y, X] or hard[l][Y, x]): continue
                u = (l, Y, X); c = STEP * math.hypot(dx, dy) * (1 if LAYS[l] == 'F.Cu' else (1.05 if LAYS[l] == 'In2.Cu' else 1.1)) + a.soft * soft[l][Y, X] * STEP * 6
                if l in HUGMASK and HUGMASK[l][Y, X]: c *= 0.35
            ng = g + c
            if ng < dist.get(u, 1e18): dist[u] = ng; prev[u] = v; heapq.heappush(heap, (ng + h[u[1], u[2]], ng, u))
    if end is None: LAST = 'no path (expanded %d)' % cnt; return None
    path = [end]
    while path[-1] in prev: path.append(prev[path[-1]])
    path.reverse()
    P = lambda v: (round(float(xs[v[2]]), 4), round(float(ys[v[1]]), 4))
    segs = []; vias = []; cur = [P(path[0])]; cl = path[0][0]
    for p0, p1 in zip(path, path[1:]):
        if p1[0] != p0[0]: segs.append((cl, cur)); vias.append(P(p0)); cl = p1[0]; cur = [P(p1)]
        else: cur.append(P(p1))
    segs.append((cl, cur))
    out = []
    for l, pts in segs:
        simp = [pts[0]]
        for i in range(1, len(pts) - 1):
            ax, ay = simp[-1]; bx, by = pts[i]; cx, cy = pts[i + 1]
            if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) > 1e-9: simp.append(pts[i])
        simp.append(pts[-1])
        if NECK_W is not None:
            # re-split at neck-zone boundaries so every segment is wholly inside or outside the zone
            zone = own.buffer(NECK_R)
            pts2 = [simp[0]]
            for p, q2 in zip(simp, simp[1:]):
                ls = LineString([p, q2]); ip = ls.intersection(zone.boundary)
                cuts = sorted([ls.project(g) for g in getattr(ip, 'geoms', [ip]) if not ip.is_empty and g.geom_type == 'Point'])
                for c in cuts:
                    pt = ls.interpolate(c); pts2.append((round(pt.x, 4), round(pt.y, 4)))
                pts2.append(q2)
            simp = pts2
        for p, q2 in zip(simp, simp[1:]):
            if p == q2: continue
            if NECK_W is not None and zone.contains(Point((p[0] + q2[0]) / 2, (p[1] + q2[1]) / 2)):
                out.append((LAYS[l], p, q2, NECK_W))
            else:
                out.append((LAYS[l], p, q2))
    # exact checks vs hard; collect soft items to rip
    rip = set()
    for sg_ in out:
        L, p, q2 = sg_[:3]; ww = sg_[3] if len(sg_) > 3 else w
        g = LineString([p, q2]).buffer(ww / 2)
        for x in b.pads + b.tracks + b.vias:
            if x.net == net or L not in x.layers or x.geom.distance(g) >= clr(x) - 1e-6: continue
            if x.kind == 'pad' or x.net in FIXEDNETS: LAST = 'exact-check hit %s %s on %s' % (x.kind, x.label, L); return None
            rip.add(x.uuid)
    for (vx, vy) in vias:
        g = Point(vx, vy).buffer(vs / 2)
        for x in b.pads + b.tracks + b.vias:
            if x.net == net or x.geom.distance(g) >= clr(x) - 1e-6: continue
            if x.kind == 'pad' or x.net in FIXEDNETS: LAST = 'via exact-check hit %s %s' % (x.kind, x.label); return None
            rip.add(x.uuid)
    return out, vias, rip, w, vs, vd

def apply(T, net, out, vias, rip, w, vs, vd):
    res = []; i = 0; pat = re.compile(r'\n\t\((segment|arc|via)\n')
    while True:
        m = pat.search(T, i)
        if not m: res.append(T[i:]); break
        s0 = m.start() + 2; e = bal(T, s0); blk = T[s0:e]; res.append(T[i:m.start()])
        u = re.search(r'\(uuid "([^"]+)"\)', blk)
        if not (u and u.group(1) in rip): res.append(T[m.start():e])
        i = e
    T = ''.join(res); add = []
    for sg_ in out:
        L, p, q2 = sg_[:3]; ww = sg_[3] if len(sg_) > 3 else w
        add.append('\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (p[0], p[1], q2[0], q2[1], ww, L, net, uuid.uuid4()))
    for vx, vy in vias:
        add.append('\t(via\n\t\t(at %g %g)\n\t\t(size %g)\n\t\t(drill %g)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (vx, vy, vs, vd, net, uuid.uuid4()))
    k = T.find('\n\t(zone') + 1
    return T[:k] + ''.join(add) + T[k:]

def prune_dangling(T):
    """remove track/via items of SELV nets that touch nothing else of their net at one end (iteratively)."""
    for _ in range(6):
        b = load(T); removed = set()
        for net in {x.net for x in b.tracks if x.net and x.net not in FIXEDNETS}:
            its = [x for x in b.pads + b.tracks + b.vias if x.net == net]
            for x in [y for y in its if y.kind == 'track']:
                m = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)', x.raw.replace('\n', ' '))
                if not m: continue
                ends = [Point(float(m.group(1)), float(m.group(2))), Point(float(m.group(3)), float(m.group(4)))]
                for e_ in ends:
                    if not any(o is not x and set(o.layers) & set(x.layers) and o.geom.distance(e_) < 1e-3 for o in its): removed.add(x.uuid); break
            for x in [y for y in its if y.kind == 'via']:
                n = sum(1 for o in its if o is not x and o.geom.intersects(x.geom))
                if n < 2: removed.add(x.uuid)
        if not removed: return T
        T = apply(T, '', [], [], removed, 0, 0, 0)
    return T

def rip_violators(T):
    b = load(T); bad = set()
    hardits = [x for x in b.pads + b.tracks + b.vias if x.kind == 'pad' or x.net in FIXEDNETS]
    tr = STRtree([x.geom for x in hardits])
    for x in b.tracks + b.vias:
        if not x.net or x.net in FIXEDNETS: continue
        for j in tr.query(x.geom.buffer(.3)):
            o = hardits[int(j)]
            if o.net == x.net or not (set(o.layers) & set(x.layers)): continue
            c = .3 if (o.net in FIELD or x.net in FIELD) else .2
            if o.geom.distance(x.geom) < c - 1e-6: bad.add(x.uuid); break
    print('pre-rip violators', len(bad)); return apply(T, '', [], [], bad, 0, 0, 0) if bad else T
