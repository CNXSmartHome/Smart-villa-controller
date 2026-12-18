"""usb_si.py BOARD : RD-102 USB D+/D- path audit: point-to-point routed length J5 -> D20 -> U3, vias, layer/reference
transitions (F.Cu over In1 GND, B.Cu over In2 +3V3), coupling (length where the pair runs parallel within 0.6 mm gap), and
IPC-2141 microstrip impedance estimates for the actual widths/gaps (JLC04161H-7628: 0.2104 mm prepreg, Er 4.4)."""
import sys, os, re, math, collections, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pcbgeom
import networkx as nx
from shapely.geometry import Point, LineString
b = pcbgeom.load(sys.argv[1])
def segs(net):
    out = []
    for x in b.tracks:
        if x.net != net: continue
        m = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)', x.raw.replace('\n', ' '))
        w = float(re.search(r'\(width ([\d.]+)\)', x.raw).group(1))
        out.append(((float(m.group(1)), float(m.group(2))), (float(m.group(3)), float(m.group(4))), x.layers[0], w))
    return out
def graph(net):
    G = nx.Graph(); S = segs(net)
    nodes = []
    for a, c, L, w in S:
        G.add_edge((L, a), (L, c), w=math.dist(a, c), layer=L, width=w); nodes += [(L, a), (L, c)]
    vias = [v for v in b.vias if v.net == net]
    for v in vias:
        c = v.geom.centroid
        ns = [n for n in G.nodes if Point(n[1]).distance(c) < 0.05]
        for p, q in itertools.combinations(ns, 2):
            if p[0] != q[0]: G.add_edge(p, q, w=0.0, via=True)
    for p in [p for p in b.pads if p.net == net]:
        G.add_node(('pad', p.label))
        for n in list(G.nodes):
            if n[0] in p.layers and Point(n[1]).within(p.geom.buffer(0.01)): G.add_edge(('pad', p.label), n, w=0.0)
    # join touching segment endpoints on same layer
    ns = [n for n in G.nodes if n[0] != 'pad']
    for p, q in itertools.combinations(ns, 2):
        if p[0] == q[0] and p != q and math.dist(p[1], q[1]) < 0.01: G.add_edge(p, q, w=0.0)
    return G, vias
def report(net, src, mid, dst):
    G, vias = graph(net)
    try:
        p1 = nx.shortest_path(G, ('pad', src), ('pad', mid), weight='w'); p2 = nx.shortest_path(G, ('pad', mid), ('pad', dst), weight='w')
    except Exception as e:
        return dict(net=net, error=str(e))
    L = lambda p: sum(G[a][c]['w'] for a, c in zip(p, p[1:]))
    nv = lambda p: sum(1 for a, c in zip(p, p[1:]) if G[a][c].get('via'))
    lay = collections.Counter()
    for p in (p1, p2):
        for a, c in zip(p, p[1:]):
            if 'layer' in G[a][c]: lay[G[a][c]['layer']] += G[a][c]['w']
    return dict(net=net, J5_to_D20=round(L(p1), 2), D20_to_U3=round(L(p2), 2), total=round(L(p1) + L(p2), 2), vias=nv(p1) + nv(p2),
                length_by_layer={k: round(v, 2) for k, v in lay.items()})
dp = report('USB_DP', 'J5.A6', 'D20.1', 'U3.5'); dm = report('USB_DM', 'J5.A7', 'D20.3', 'U3.6')
print(dp); print(dm)
if 'total' in dp and 'total' in dm: print('skew (point-to-point) %.2f mm' % abs(dp['total'] - dm['total']))
# coupling: length of DP segments with a DM segment on the same layer, parallel within 10 deg and edge gap <= 0.6 mm
P, M = segs('USB_DP'), segs('USB_DM'); coupled = 0
for a, c, L, w in P:
    s = LineString([a, c]); ang = math.atan2(c[1] - a[1], c[0] - a[0])
    for a2, c2, L2, w2 in M:
        if L2 != L: continue
        ang2 = math.atan2(c2[1] - a2[1], c2[0] - a2[0]); d = abs((ang - ang2 + math.pi / 2) % math.pi - math.pi / 2)
        if d < math.radians(10) and s.distance(LineString([a2, c2])) - (w + w2) / 2 <= 0.6:
            coupled += s.intersection(LineString([a2, c2]).buffer(0.6 + w2)).length; break
tot = sum(math.dist(a, c) for a, c, _, _ in P)
print('coupled length %.2f of %.2f mm (%.0f%%)' % (coupled, tot, 100 * coupled / tot if tot else 0))
h, t_, er = 0.2104, 0.035, 4.4
z0 = lambda w: 87 / math.sqrt(er + 1.41) * math.log(5.98 * h / (0.8 * w + t_))
zd = lambda w, s: 2 * z0(w) * (1 - 0.48 * math.exp(-0.96 * s / h))
print('IPC-2141 estimate: 0.2 mm F.Cu microstrip Z0 = %.1f ohm; uncoupled pair (s>=1 mm) Zdiff ~ %.0f ohm; target 90 ohm needs w~%.2f mm @ s=0.15 mm' %
      (z0(0.2), 2 * z0(0.2), min((abs(zd(w / 100, 0.15) - 90), w / 100) for w in range(10, 60))[1]))
