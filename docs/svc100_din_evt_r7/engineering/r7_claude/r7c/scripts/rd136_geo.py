"""R7C C6: RD-136 closure evidence - free-angle geometry audit of every routed segment on the board.
angle class, acute junctions (acid-trap candidates), short segments, widths vs net class, length of the long nets."""
import re, sys, math, json, collections
sys.path.insert(0, 'pipe'); import pcbgeom as P
t = open(sys.argv[1]).read(); B = P.load(sys.argv[1])
segs = []
for s, e, sg in P.blocks(t, 'segment'):
    a = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', sg); b = re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', sg)
    w = float(re.search(r'\(width ([\d.]+)\)', sg).group(1)); L = re.search(r'\(layer "([^"]+)"\)', sg).group(1)
    net = P._net(sg); p = (float(a.group(1)), float(a.group(2))); q = (float(b.group(1)), float(b.group(2)))
    segs.append(dict(net=net, layer=L, w=w, p=p, q=q, len=math.dist(p, q)))
def ang(s):
    return math.degrees(math.atan2(s['q'][1] - s['p'][1], s['q'][0] - s['p'][0])) % 180
def cls(a):
    r = min(abs(a - k) for k in (0, 45, 90, 135, 180))
    return 'ortho/45' if r < 0.05 else 'free'
C = collections.Counter(); free_by_net = collections.defaultdict(lambda: [0, 0.0])
for s in segs:
    if s['len'] < 1e-6: continue
    c = cls(ang(s)); C[c] += 1
    if c == 'free': free_by_net[s['net']][0] += 1; free_by_net[s['net']][1] += s['len']
# junctions: endpoints shared by >=2 segments of the same net and layer -> interior angle
ends = collections.defaultdict(list)
for i, s in enumerate(segs):
    for k, pt in (('p', s['p']), ('q', s['q'])):
        ends[(s['net'], s['layer'], round(pt[0], 4), round(pt[1], 4))].append((i, k))
acute = []
for key, lst in ends.items():
    if len(lst) < 2: continue
    vecs = []
    for i, k in lst:
        s = segs[i]; o = s['q'] if k == 'p' else s['p']; x0, y0 = key[2], key[3]
        if s['len'] < 1e-6: continue
        vecs.append(((o[0] - x0) / s['len'], (o[1] - y0) / s['len'], i))
    for a_ in range(len(vecs)):
        for b_ in range(a_ + 1, len(vecs)):
            u, v = vecs[a_], vecs[b_]
            th = math.degrees(math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))))
            if th < 90 - 1e-6:
                acute.append(dict(net=key[0], layer=key[1], at=[key[2], key[3]], angle=round(th, 2), widths=[segs[u[2]]['w'], segs[v[2]]['w']]))
short = [s for s in segs if 1e-6 < s['len'] < 0.1]
zero = [s for s in segs if s['len'] <= 1e-6]
widths = collections.Counter((s['net'] in ('AC_L', 'AC_LF', 'AC_N', 'COM', 'COM_F', 'OUT1', 'OUT2', 'OUT3', 'OUT4'), s['w']) for s in segs)
nl = collections.defaultdict(float)
for s in segs: nl[s['net']] += s['len']
out = dict(segments=len(segs), angle_class=dict(C), free_by_net={k: [v[0], round(v[1], 2)] for k, v in sorted(free_by_net.items(), key=lambda x: -x[1][1])},
           acute_junctions=sorted(acute, key=lambda a: a['angle']), short_segments_lt_0p1=len(short), zero_length=len(zero),
           min_width=min(s['w'] for s in segs), width_hist={'%s %.3f' % ('MAINS' if k[0] else 'other', k[1]): v for k, v in sorted(widths.items())},
           net_length={k: round(nl[k], 1) for k in ('ETH_MISO', 'ETH_MOSI', 'ETH_SCLK', 'LAN_SCLK_B', 'LAN_MOSI_B', 'PLS_N', 'RTS', 'ETH_RST', 'USB_P', 'USB_N') if k in nl})
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print('segments', len(segs), dict(C), 'free nets', len(free_by_net), 'acute junctions', len(acute), 'min acute', min([a['angle'] for a in acute], default=None))
print('short<0.1', len(short), 'zero', len(zero), 'min width', out['min_width'])
print('free top:', list(out['free_by_net'].items())[:12]); print('lengths', out['net_length'])
for a in out['acute_junctions'][:15]: print('  acute', a)
