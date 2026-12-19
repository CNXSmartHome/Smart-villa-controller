#!/usr/bin/env python3
"""placer.py BOARD OUT.json --seed N --mode {anneal,blocks} [--wpow 1] [--iters 150000]
Block-aware simulated-annealing placer for SVC-100 SELV parts (RD-106).
 * movable = all footprints not in blocks.FIXED; each keeps its side (F/B); rotations 0/90/180/270.
 * legal = courtyard (or pad hull +0.25) inside the SELV region of its side, no overlap with other courtyards on the same
   side, no overlap with any THT pad (+0.4) on either side, pads >= 8.7 mm from MAINS copper, outside MAINS_ISO (+0.3),
   outside mounting-hole discs (r 3.5) and B-side enclosure-support keep-outs, >= 0.8 mm inside the board edge.
 * cost = sum_nets w_net * HPWL (GND/+3V3 excluded: plane fanout) + block cohesion + penalties.
 * mode 'blocks': initial positions from a block floorplan (anchor rectangles), else start from the board.
Output JSON {ref: [x, y, rot]} for movefp.py, plus metrics."""
import sys, os, re, math, json, random, argparse, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import pcbgeom, courtyard, blocks
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity
from shapely.prepared import prep

ap = argparse.ArgumentParser(); ap.add_argument('board'); ap.add_argument('out')
ap.add_argument('--seed', type=int, default=1); ap.add_argument('--mode', default='anneal')
ap.add_argument('--iters', type=int, default=150000); ap.add_argument('--cohesion', type=float, default=0.15)
ap.add_argument('--fbias', type=float, default=0.0)
ap.add_argument('--regions', default=''); ap.add_argument('--dens', type=float, default=0.0); ap.add_argument('--cap', type=float, default=3.0); ap.add_argument('--bin', type=float, default=2.0)
a = ap.parse_args(); random.seed(a.seed)
T = open(a.board).read(); b = pcbgeom.load(a.board)
MAINS = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
NOWEIGHT = {'GND', '+3V3'}
W = collections.defaultdict(lambda: 1.0)
for n in ('+5V','+5V_PSU','RLY_5V','VBUS','LAN_3V3'): W[n] = 2.0
for n in ('USB_DP','USB_DM'): W[n] = 4.0
for n in ('ETH_SCLK','ETH_MOSI','ETH_MISO','ETH_CS','LAN_SCLK','LAN_MOSI','LAN_CS','LAN_SCLK_B','LAN_MOSI_B'): W[n] = 2.0
for n in ('SW','BST'): W[n] = 6.0

fpd = {f['ref']: f for f in b.footprints}
pads = collections.defaultdict(list)
for p in b.pads: pads[p.label.split('.')[0]].append(p)
court = {r: g for r, s, g in courtyard.all_courts(T)}
def rot_pt(x, y, deg):   # KiCad: board = fp + R(deg) * local ; R maps (x,y)->(x c + y s, -x s + y c)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return x * c + y * s, -x * s + y * c
class Part: pass
parts = {}
for r, f in fpd.items():
    P = Part(); P.ref = r; P.side = f['layer']; P.x, P.y, P.rot = f['x'], f['y'], f['rot'] % 360
    g = court.get(r)
    if g is None: g = unary_union([p.geom for p in pads[r]]).convex_hull.buffer(0.25) if pads[r] else Point(f['x'], f['y']).buffer(0.5)
    # local shape (unrotated)
    P.local = affinity.rotate(affinity.translate(g, -f['x'], -f['y']), P.rot, origin=(0, 0))   # undo board rotation (shapely ccw-positive in y-down = cw visual)
    P.pads = []
    for p in pads[r]:
        c = p.geom.centroid; lx, ly = rot_pt(c.x - f['x'], c.y - f['y'], -P.rot)
        P.pads.append((p.net, lx, ly, len([l for l in p.layers if l.endswith('.Cu')]) > 2, p.geom))
    P.fixed = r in blocks.FIXED
    P.block = blocks.block_of(r)
    parts[r] = P
# sanity: local->board reproduces current pad centroids
def shape(P, x=None, y=None, rot=None):
    x = P.x if x is None else x; y = P.y if y is None else y; rot = P.rot if rot is None else rot
    return affinity.translate(affinity.rotate(P.local, -rot, origin=(0, 0)), x, y)
def padpos(P, x=None, y=None, rot=None):
    x = P.x if x is None else x; y = P.y if y is None else y; rot = P.rot if rot is None else rot
    out = []
    for n, lx, ly, tht, g in P.pads:
        dx, dy = rot_pt(lx, ly, rot); out.append((n, x + dx, y + dy, tht))
    return out
err = max((abs(px - p.geom.centroid.x) + abs(py - p.geom.centroid.y)) for P in parts.values() for (n, px, py, t), p in zip(padpos(P), pads[P.ref]))
shp_err = max(shape(P).symmetric_difference(court[P.ref]).area for P in parts.values() if court.get(P.ref) is not None)
print('transform self-check: pad err %.4f mm, courtyard err %.4f mm2' % (err, shp_err), flush=True)
assert err < 0.01 and shp_err < 0.01

# ---- regions
board = box(50.8, 40.8, 149.2, 124.2)
iso = unary_union([Polygon(z['outline']) for z in b.zones if z['name'] == 'MAINS_ISO']).buffer(0.3)
mains_cu = unary_union([x.geom for x in b.tracks + b.vias + b.pads if x.net in MAINS]).buffer(8.7)
holes = unary_union([Point(f['x'], f['y']).buffer(3.5) for f in b.footprints if f['ref'].startswith('H')])
encl = unary_union([Polygon(z['outline']) for z in b.zones if z['name'] == 'ENCL_BOTTOM_SUPPORTS'])
fixed_tht = unary_union([g.buffer(0.4) for P in parts.values() if P.fixed for (n, lx, ly, tht, g) in P.pads if tht] or [Point(0, 0).buffer(0.01)])
fixed_side = {s: unary_union([shape(P) for P in parts.values() if P.fixed and P.side == s]) for s in ('F.Cu', 'B.Cu')}
region = {}
for s in ('F.Cu', 'B.Cu'):
    r = board.difference(iso).difference(mains_cu).difference(holes).difference(fixed_tht).difference(fixed_side[s])
    if s == 'B.Cu': r = r.difference(encl)
    region[s] = r
prepR = {s: prep(region[s]) for s in region}
mov = [P for P in parts.values() if not P.fixed]
print('movable', len(mov), 'fixed', len(parts) - len(mov), 'region F %.0f mm2 B %.0f mm2' % (region['F.Cu'].area, region['B.Cu'].area), flush=True)

# ---- nets
netpins = collections.defaultdict(list)   # net -> list of (ref, pad index)
for P in parts.values():
    for i, (n, lx, ly, tht, g) in enumerate(P.pads):
        if n and n not in NOWEIGHT and n not in MAINS: netpins[n].append((P.ref, i))
nets_of = collections.defaultdict(set)
for n, pl in netpins.items():
    for r, i in pl: nets_of[r].add(n)
cache = {}
def pinxy(r, i):
    P = parts[r]; n, lx, ly, tht, g = P.pads[i]; dx, dy = rot_pt(lx, ly, P.rot); return P.x + dx, P.y + dy
def hpwl(n):
    xs, ys = zip(*(pinxy(r, i) for r, i in netpins[n])); return W[n] * ((max(xs) - min(xs)) + (max(ys) - min(ys)))
netcost = {n: hpwl(n) for n in netpins if len(netpins[n]) > 1}

# ---- pin density bins (all pads of all parts; GND/+3V3 pins count half: they only need a fanout via)
BIN = a.bin
dens = collections.Counter()
def pinbins(P, x=None, y=None, rot=None):
    out = collections.Counter()
    for (n, px, py, tht) in padpos(P, x, y, rot):
        out[(int(px // BIN), int(py // BIN))] += 0.5 if n in NOWEIGHT else 1.0
    return out
for P in parts.values(): dens.update(pinbins(P))
def dcost(cells):
    return a.dens * sum(max(0.0, dens[c] - a.cap) ** 2 for c in cells)
REG = {}
if a.regions:
    for spec in a.regions.split(';'):
        k, v = spec.split('='); REG[k] = tuple(map(float, v.split(',')))
# ---- block floorplan anchors (mm); used for cohesion target and 'blocks' init
ANCH = {
 'DI': (100, 115), 'RS485': (77, 112), 'USBUART': (118, 113), 'LAN': (134, 108), 'PSUMON': (66, 100),
 'RELAYDRV': (103, 88), 'INHIBIT': (80, 90), 'MCU': (110, 100), 'BUCK': (87, 100), 'TP': (64, 85),
}
def bcent(blk):
    ps = [P for P in parts.values() if P.block == blk]
    return (sum(p.x for p in ps) / len(ps), sum(p.y for p in ps) / len(ps)) if ps else (0, 0)

# ---- overlap bookkeeping
geom = {P.ref: shape(P) for P in parts.values()}
def legal_cost(P, g):
    c = 0.0
    if not prepR[P.side].contains(g):
        c += 40.0 * (g.difference(region[P.side]).area + 0.05)
    for Q in mov:
        if Q is P or Q.side != P.side: continue
        h = geom[Q.ref]
        if g.bounds[0] > h.bounds[2] or h.bounds[0] > g.bounds[2] or g.bounds[1] > h.bounds[3] or h.bounds[1] > g.bounds[3]: continue
        ia = g.intersection(h).area
        if ia > 1e-6: c += 40.0 * (ia + 0.05)
    return c
def total_legal():
    return sum(legal_cost(P, geom[P.ref]) for P in mov) / 2 + sum(0 for _ in [0])
if a.mode == 'blocks':
    # scatter each movable part around its block anchor; annealing legalizes
    for P in mov:
        if P.block in REG:
            x0, y0, x1, y1 = REG[P.block]; P.x, P.y = random.uniform(x0, x1), random.uniform(y0, y1)
        else:
            ax_, ay_ = ANCH.get(P.block, (P.x, P.y)); P.x, P.y = ax_ + random.uniform(-6, 6), ay_ + random.uniform(-4, 4)
        geom[P.ref] = shape(P)
    netcost = {n: hpwl(n) for n in netpins if len(netpins[n]) > 1}
def coh(P, x, y):
    if P.block in REG:
        x0, y0, x1, y1 = REG[P.block]
        dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
        return 8.0 * (dx + dy) + a.cohesion * math.hypot(x - BC[P.block][0], y - BC[P.block][1])
    if P.block in ('TP', 'MISC'): return 0.0
    cx, cy = BC[P.block]; return a.cohesion * math.hypot(x - cx, y - cy)
BC = {k: bcent(k) for k in set(P.block for P in parts.values())}
pen = {P.ref: legal_cost(P, geom[P.ref]) for P in mov}
E = sum(netcost.values()) + sum(pen.values()) + sum(coh(P, P.x, P.y) for P in mov)
print('start E %.0f (wire %.0f, penalty %.0f)' % (E, sum(netcost.values()), sum(pen.values())), flush=True)
T0, T1 = 30.0, 0.05
for it in range(a.iters):
    t = T0 * (T1 / T0) ** (it / a.iters)
    if it % 2000 == 0: BC = {k: bcent(k) for k in BC}
    P = random.choice(mov); ox, oy, orot = P.x, P.y, P.rot
    mv = random.random()
    if mv < 0.75:
        s = max(0.25, 12.0 * t / T0 + 0.25); nx, ny, nr = ox + random.gauss(0, s), oy + random.gauss(0, s), orot
    elif mv < 0.9:
        nx, ny, nr = ox, oy, (orot + random.choice((90, 180, 270))) % 360
    else:
        Q = random.choice(mov)
        if Q is P or Q.side != P.side: continue
        nx, ny, nr = Q.x, Q.y, orot
    nx = round(nx / 0.05) * 0.05; ny = round(ny / 0.05) * 0.05
    g = shape(P, nx, ny, nr)
    newpen = legal_cost(P, g)
    affected = [n for n in nets_of[P.ref] if n in netcost]
    oldw = sum(netcost[n] for n in affected); oldc = coh(P, ox, oy)
    P.x, P.y, P.rot = nx, ny, nr
    neww = {n: hpwl(n) for n in affected}
    ob = pinbins(P, ox, oy, orot); nb = pinbins(P, nx, ny, nr); cells = set(ob) | set(nb)
    d0 = dcost(cells); dens.subtract(ob); dens.update(nb); d1 = dcost(cells)
    dE = (sum(neww.values()) - oldw) + (coh(P, nx, ny) - oldc) + 2 * (newpen - pen[P.ref]) + (d1 - d0)
    if dE < 0 or random.random() < math.exp(-dE / t):
        geom[P.ref] = g; netcost.update(neww)
        # update neighbour penalties lazily: recompute this part's and overlapped parts' penalty
        pen[P.ref] = newpen
        for Q in mov:
            if Q is not P and Q.side == P.side and geom[Q.ref].intersects(g.buffer(2)): pen[Q.ref] = legal_cost(Q, geom[Q.ref])
        E += dE
    else:
        P.x, P.y, P.rot = ox, oy, orot; dens.subtract(nb); dens.update(ob)
    if it % 20000 == 0:
        print('it %d T %.2f wire %.0f penalty %.1f dens %.0f' % (it, t, sum(netcost.values()), sum(pen.values()), dcost(list(dens))), flush=True)
# final legalization: greedy nudge of any illegal part
illegal = [P for P in mov if legal_cost(P, geom[P.ref]) > 0]
for P in illegal:
    best = None
    for r in [k * 0.25 for k in range(0, 60)]:
        n = max(1, int(2 * math.pi * r / 0.25))
        for k in range(n):
            for rot in (P.rot, (P.rot + 90) % 360, (P.rot + 180) % 360, (P.rot + 270) % 360):
                x = round((P.x + r * math.cos(2 * math.pi * k / n)) / 0.05) * 0.05; y = round((P.y + r * math.sin(2 * math.pi * k / n)) / 0.05) * 0.05
                g = shape(P, x, y, rot)
                if legal_cost(P, g) == 0: best = (x, y, rot, g); break
            if best: break
        if best: break
    if best: P.x, P.y, P.rot, geom[P.ref] = best[0], best[1], best[2], best[3]
still = [P.ref for P in mov if legal_cost(P, geom[P.ref]) > 0]
wire = sum(hpwl(n) for n in netpins if len(netpins[n]) > 1)
print('final wire %.0f, illegal %d %s, density over-cap cells %d' % (wire, len(still), still, sum(1 for c in dens if dens[c] > a.cap)), flush=True)
json.dump(dict(place={P.ref: [round(P.x, 3), round(P.y, 3), P.rot] for P in mov}, wire=wire, illegal=still, seed=a.seed, mode=a.mode), open(a.out, 'w'), indent=0)
