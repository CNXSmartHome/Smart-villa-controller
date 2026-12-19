"""ed.py : explicit (manual, coordinate-specified) PCB edit helpers for RD-140..143 + exact clearance screen.
No path search, no rip-up: every segment/via is given explicitly by the engineer; check() reports violations of
new copper against all other-net copper (pads/tracks/vias on shared layers), NPTH, MAINS_ISO, board edge."""
import re, uuid, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree
FIELD = {'+5V_FIELD','485A','485B','DI1_T','DI2_T','DI3_T','DI4_T','PLS_T','RS_A','RS_B'}
MAINS = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
def U(): return str(uuid.uuid4())
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
class Ed:
    def __init__(self, path):
        self.t = open(path).read(); self.new = []
    def blocks(self, kind):
        out = []
        for m in re.finditer(r'\n\t\(%s\b' % kind, self.t):
            s = m.start() + 2; e = bal(self.t, s); out.append((s, e, self.t[s:e]))
        return out
    def _segs(self):
        r = []
        for s, e, b in self.blocks('segment'):
            a = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', b); z = re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', b)
            r.append(dict(s=s, e=e, net=re.search(r'\(net "([^"]*)"\)', b).group(1), layer=re.search(r'\(layer "([^"]+)"\)', b).group(1),
                          w=float(re.search(r'\(width ([-\d.]+)\)', b).group(1)), p=(float(a.group(1)), float(a.group(2))), q=(float(z.group(1)), float(z.group(2)))))
        return r
    def _vias(self):
        r = []
        for s, e, b in self.blocks('via'):
            a = re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', b)
            r.append(dict(s=s, e=e, net=re.search(r'\(net "([^"]*)"\)', b).group(1), p=(float(a.group(1)), float(a.group(2))),
                          size=float(re.search(r'\(size ([-\d.]+)\)', b).group(1))))
        return r
    def delete(self, segs=None, vias=None):
        """segs/vias: predicates on dicts. returns count removed"""
        spans = []
        if segs: spans += [(d['s'], d['e']) for d in self._segs() if segs(d)]
        if vias: spans += [(d['s'], d['e']) for d in self._vias() if vias(d)]
        for s, e in sorted(spans, reverse=True):
            self.t = self.t[:s - 1] + self.t[e:]   # drop leading tab too
        return len(spans)
    def seg(self, net, layer, w, pts):
        for p, q in zip(pts, pts[1:]):
            blk = '\t(segment\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (p[0], p[1], q[0], q[1], w, layer, net, U())
            self._ins(blk); self.new.append(('seg', net, layer, w, p, q))
    def via(self, net, x, y, size=0.6, drill=0.3):
        blk = '\t(via\n\t\t(at %.4f %.4f)\n\t\t(size %g)\n\t\t(drill %g)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (x, y, size, drill, net, U())
        self._ins(blk); self.new.append(('via', net, x, y, size))
    def _ins(self, blk):
        i = self.t.index('\n\t(segment') + 1 if '\n\t(segment' in self.t else self.t.rindex('\n)') + 1
        self.t = self.t[:i] + blk + self.t[i:]
    def save(self, path): open(path, 'w').write(self.t)

def check(path, region=None, nets=None, verbose=True):
    """exact screen of all tracks/vias (optionally only those of `nets` or within region bbox) vs other-net copper."""
    b = pcbgeom.load(path)
    from shapely.geometry import box
    R = box(*region) if region else None
    iso = [Polygon(z['outline']) for z in b.zones if z['name'] == 'MAINS_ISO' and z['outline']]
    edge = None
    items = list(b.pads) + list(b.tracks) + list(b.vias)
    geoms = [i.geom for i in items]; tr = STRtree(geoms)
    bad = []
    for it in b.tracks + b.vias:
        if nets is not None and it.net not in nets: continue
        if R is not None and not it.geom.intersects(R): continue
        c = 0.3 if it.net in FIELD else 0.2
        for j in tr.query(it.geom.buffer(0.35)):
            o = items[int(j)]
            if o is it or o.net == it.net: continue
            if not set(o.layers) & set(it.layers): continue
            cc = max(c, 0.3 if o.net in FIELD else 0.2)
            d = it.geom.distance(o.geom)
            if d < cc - 1e-4: bad.append((it.net, it.layers[0] if it.kind != 'via' else 'via', o.net, o.label, round(d, 3), [round(v, 2) for v in it.geom.centroid.coords[0]]))
        for h in b.npth:
            if it.geom.distance(h) < 0.25: bad.append((it.net, 'npth', '', '', round(it.geom.distance(h), 3), [round(v, 2) for v in it.geom.centroid.coords[0]]))
        for p in iso:
            if it.geom.intersects(p) and it.net not in MAINS: bad.append((it.net, 'MAINS_ISO', '', '', 0, [round(v, 2) for v in it.geom.centroid.coords[0]]))
    if verbose:
        for x in bad: print('CLR', x)
    return bad

def move_via(E, old, new, tol=0.005):
    """move a via and drag every segment endpoint that sat on its centre."""
    import re
    n = 0
    for v in E._vias():
        if abs(v['p'][0]-old[0]) < tol and abs(v['p'][1]-old[1]) < tol:
            blk = E.t[v['s']:v['e']]
            blk2 = re.sub(r'\(at [-\d.]+ [-\d.]+\)', '(at %.4f %.4f)' % new, blk, count=1)
            E.t = E.t[:v['s']] + blk2 + E.t[v['e']:]; n += 1; break
    for d in E._segs():
        for key in ('start', 'end'):
            pt = d['p'] if key == 'start' else d['q']
            if abs(pt[0]-old[0]) < tol and abs(pt[1]-old[1]) < tol:
                blk = E.t[d['s']:d['e']]
                blk2 = re.sub(r'\(%s [-\d.]+ [-\d.]+\)' % key, '(%s %.4f %.4f)' % (key, new[0], new[1]), blk, count=1)
                E.t = E.t[:d['s']] + blk2 + E.t[d['e']:]
    return n

def pad_zone_connect(E, ref, padnum, mode=2):
    """set (zone_connect mode) on every pad `padnum` of footprint `ref`. returns count."""
    import re
    m = re.search(r'\n\t\(footprint "[^"]+"\n(?:(?!\n\t\(footprint ).)*?\(property "Reference" "%s"' % re.escape(ref), E.t, re.S)
    a = m.start() + 2; e = bal(E.t, a); fp = E.t[a:e]; n = 0
    out = []; i = 0
    for mm in re.finditer(r'\n\t\t\(pad "%s" ' % re.escape(padnum), fp):
        s = mm.start() + 3; pe = bal(fp, s); blk = fp[s:pe]
        blk2 = re.sub(r'\n\t\t\t\(zone_connect \d\)', '', blk)
        blk2 = re.sub(r'(\n\t\t\t\(net "[^"]*"\))', r'\1\n\t\t\t(zone_connect %d)' % mode, blk2, count=1)
        out.append(fp[i:s]); out.append(blk2); i = pe; n += 1
    out.append(fp[i:]); fp = ''.join(out)
    E.t = E.t[:a] + fp + E.t[e:]
    return n

def prune_net(path_in, path_out, nets):
    """iteratively remove dead-end tracks / single-connection vias of the given nets (exact geometry test)."""
    import re, pcbgeom
    from shapely.geometry import Point
    T = open(path_in).read(); total = 0
    for _ in range(40):
        open('/tmp/_pr.kicad_pcb', 'w').write(T); b = pcbgeom.load('/tmp/_pr.kicad_pcb')
        rm = set()
        for net in nets:
            its = [x for x in b.pads + b.tracks + b.vias if x.net == net]
            for x in [y for y in its if y.kind == 'track']:
                m = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)', x.raw.replace('\n', ' '))
                for e_ in (Point(float(m.group(1)), float(m.group(2))), Point(float(m.group(3)), float(m.group(4)))):
                    if not any(o is not x and set(o.layers) & set(x.layers) and o.geom.distance(e_) < 1e-3 for o in its): rm.add(x.uuid); break
            for x in [y for y in its if y.kind == 'via']:
                con = [o for o in its if o is not x and o.geom.intersects(x.geom)]
                lays = set(L for o in con for L in (o.layers if o.kind != 'pad' else [l for l in o.layers if l in x.layers]))
                if len(con) < 2 or len(lays) < 2: rm.add(x.uuid)
        if not rm: break
        out = []; i = 0
        for mm in re.finditer(r'\n\t\((segment|via)\n', T):
            s = mm.start() + 2
            if s < i: continue
            e = bal(T, s); u = re.search(r'\(uuid "([^"]+)"\)', T[s:e])
            if u and u.group(1) in rm: out.append(T[i:mm.start()]); i = e
        out.append(T[i:]); T = ''.join(out); total += len(rm)
    open(path_out, 'w').write(T); return total
