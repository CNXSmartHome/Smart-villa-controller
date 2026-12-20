#!/usr/bin/env python3
"""labeler.py (shares the silk model of silkfix.py)
silkfix.py BOARD OUT --rpt DRC.rpt [--refs all|warned] [--log LOG.json]
RD-152H: re-place footprint Reference fields that take part in silkscreen DRC warnings.
Only the Reference property position/angle (and, as a last resort, its size >= 0.8 mm or its visibility on silk) changes.
Footprint graphics (pin-1 marks, polarity marks, outlines), user texts (terminal labels, MAINS warnings, channel numbers,
board revision) and copper are never touched. No DRC rule or severity is changed.
Placement test (conservative): text box from KiCad newstroke metrics (advance 0.9*size per glyph incl. spacing, height
1.0*size) + thickness, kept >= MARG from every other silk item on that side, from every pad copper/mask opening on that
side (and THT pads), and >= EDGE from the board outline."""
import re, sys, math, json, argparse, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--labels', required=True)
ap.add_argument('--log', default='silkfix.json'); ap.add_argument('--marg', type=float, default=0.15); ap.add_argument('--edge', type=float, default=0.5)
ap.add_argument('--maxr', type=float, default=4.0)
a = ap.parse_args(); MARG, EDGE = a.marg, a.edge
T = open(a.inp).read()

def sexp_end(t, i):
    d = 0; j = i
    while True:
        c = t[j]
        if c == '"':
            j += 1
            while t[j] != '"':
                if t[j] == '\\': j += 1
                j += 1
        elif c == '(':
            d += 1
        elif c == ')':
            d -= 1
            if d == 0: return j + 1
        j += 1
def children(t, s, e, head):
    i = s + 1; out = []
    while True:
        i = t.find('(' + head, i)
        if i < 0 or i >= e: return out
        j = sexp_end(t, i); out.append((i, j)); i = j
F = re.compile(r'[-\d.]+')
def nums(s): return [float(x) for x in F.findall(s)]
def rot(x, y, a):
    r = math.radians(a); return (x * math.cos(r) + y * math.sin(r), -x * math.sin(r) + y * math.cos(r))

# ---- footprints
FPS = []
i = 0
while True:
    i = T.find('\n\t(footprint "', i)
    if i < 0: break
    s = i + 2; e = sexp_end(T, s); blk = T[s:e]
    side = re.search(r'\(layer "([^"]+)"\)', blk).group(1)
    m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk)
    fx, fy, fa = float(m.group(1)), float(m.group(2)), float(m.group(3) or 0)
    ref = re.search(r'\(property "Reference" "([^"]*)"', blk).group(1)
    FPS.append(dict(s=s, e=e, side=side, fx=fx, fy=fy, fa=fa, ref=ref)); i = e
def to_abs(fp, x, y):
    dx, dy = rot(x, y, fp['fa']); return (fp['fx'] + dx, fp['fy'] + dy)
def to_loc(fp, X, Y):
    return rot(X - fp['fx'], Y - fp['fy'], -fp['fa'])

# ---- silk graphics (footprint + board level), pads, texts
SILK = {'F.SilkS': [], 'B.SilkS': []}   # (geom, owner, kind)
PADS = {'F.SilkS': [], 'B.SilkS': []}
REFS = {}
def gshape(kind, sub, xf, owner):
    lay = re.search(r'\(layer "([^"]+)"\)', sub)
    if not lay or lay.group(1) not in SILK: return
    L = lay.group(1); w = re.search(r'\(width ([\d.]+)\)', sub); w = float(w.group(1)) if w else 0.12
    g = None
    if kind in ('fp_line', 'gr_line'):
        p = nums(re.search(r'\(start [^)]*\)', sub).group(0)); q = nums(re.search(r'\(end [^)]*\)', sub).group(0))
        g = LineString([xf(*p), xf(*q)]).buffer(w / 2)
    elif kind in ('fp_rect', 'gr_rect'):
        p = nums(re.search(r'\(start [^)]*\)', sub).group(0)); q = nums(re.search(r'\(end [^)]*\)', sub).group(0))
        c = [xf(p[0], p[1]), xf(q[0], p[1]), xf(q[0], q[1]), xf(p[0], q[1])]
        g = Polygon(c).exterior.buffer(w / 2) if '(fill no' in sub or '(fill none' in sub or 'fill' not in sub else Polygon(c).buffer(w / 2)
    elif kind in ('fp_circle', 'gr_circle'):
        c = nums(re.search(r'\(center [^)]*\)', sub).group(0)); q = nums(re.search(r'\(end [^)]*\)', sub).group(0))
        r = math.dist(c, q); C = Point(xf(*c))
        g = C.buffer(r + w / 2) if re.search(r'\(fill (yes|solid)', sub) else C.buffer(r + w / 2).difference(C.buffer(max(r - w / 2, 0)))
    elif kind in ('fp_arc', 'gr_arc'):
        p = nums(re.search(r'\(start [^)]*\)', sub).group(0)); m_ = nums(re.search(r'\(mid [^)]*\)', sub).group(0)); q = nums(re.search(r'\(end [^)]*\)', sub).group(0))
        g = LineString([xf(*p), xf(*m_), xf(*q)]).buffer(w / 2)
    elif kind in ('fp_poly', 'gr_poly'):
        pts = [xf(*nums(x)) for x in re.findall(r'\(xy [^)]*\)', sub)]
        if len(pts) >= 3:
            P = Polygon(pts).buffer(0)
            g = P.buffer(w / 2) if not re.search(r'\(fill no', sub) else P.exterior.buffer(w / 2)
    if g is not None and not g.is_empty: SILK[L].append((g, owner, kind))

def text_box(x, y, ang, s, size, thick, just=''):
    n = max(len(s), 1); w = n * 0.9 * size + thick; h = 1.0 * size + thick
    if 'left' in just: x0 = 0
    elif 'right' in just: x0 = -w
    else: x0 = -w / 2
    b = box(x0, -h / 2, x0 + w, h / 2)
    b = affinity.rotate(b, -ang, origin=(0, 0)) if ang else b   # KiCad angle is CCW on screen (y down)
    return affinity.translate(b, x, y)

for fp in FPS:
    blk = T[fp['s']:fp['e']]; xf = lambda x, y, fp=fp: to_abs(fp, x, y)
    for kind in ('fp_line', 'fp_rect', 'fp_circle', 'fp_arc', 'fp_poly'):
        for s, e in children(T, fp['s'], fp['e'], kind + ' '):
            gshape(kind, T[s:e], xf, fp['ref'])
        for s, e in children(T, fp['s'], fp['e'], kind + '\n'):
            gshape(kind, T[s:e], xf, fp['ref'])
    # texts: properties visible on silk + fp_text
    for s, e in children(T, fp['s'], fp['e'], 'property "'):
        sub = T[s:e]; m = re.match(r'\(property "([^"]+)" "([^"]*)"', sub)
        lay = re.search(r'\(layer "([^"]+)"\)', sub)
        if not lay or lay.group(1) not in SILK: continue
        if re.search(r'\(hide yes\)', sub): continue
        at = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', sub)
        sz = re.search(r'\(size ([\d.]+) ([\d.]+)\)', sub); th = re.search(r'\(thickness ([\d.]+)\)', sub)
        size = float(sz.group(2)) if sz else 1.0; thick = float(th.group(1)) if th else 0.15
        X, Y = to_abs(fp, float(at.group(1)), float(at.group(2))); ang = float(at.group(3) or 0)
        just = (re.search(r'\(justify([^)]*)\)', sub) or [None, ''])[1] if re.search(r'\(justify', sub) else ''
        g = text_box(X, Y, ang, m.group(2), size, thick, just)
        if m.group(1) == 'Reference':
            REFS[fp['ref']] = dict(fp=fp, s=s, e=e, L=lay.group(1), X=X, Y=Y, ang=ang, size=size, thick=thick, txt=m.group(2), g=g, just=just)
        else:
            SILK[lay.group(1)].append((g, fp['ref'], 'prop:' + m.group(1)))
    for s, e in children(T, fp['s'], fp['e'], 'fp_text '):
        sub = T[s:e]; lay = re.search(r'\(layer "([^"]+)"\)', sub)
        if not lay or lay.group(1) not in SILK or re.search(r'\(hide yes\)|\bhide\b', sub): continue
        m = re.match(r'\(fp_text \w+ "([^"]*)"', sub); at = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', sub)
        sz = re.search(r'\(size ([\d.]+) ([\d.]+)\)', sub); th = re.search(r'\(thickness ([\d.]+)\)', sub)
        X, Y = to_abs(fp, float(at.group(1)), float(at.group(2)))
        SILK[lay.group(1)].append((text_box(X, Y, float(at.group(3) or 0), m.group(1) if m else 'X', float(sz.group(2)) if sz else 1, float(th.group(1)) if th else .15), fp['ref'], 'fp_text'))
    # pads
    for s, e in children(T, fp['s'], fp['e'], 'pad "'):
        sub = T[s:e]; at = nums(re.search(r'\(at [^)]*\)', sub).group(0)); sz = nums(re.search(r'\(size [^)]*\)', sub).group(0))
        lays = re.search(r'\(layers ([^)]*)\)', sub).group(1)
        X, Y = to_abs(fp, at[0], at[1]); pa = at[2] if len(at) > 2 else 0
        shape = re.match(r'\(pad "[^"]*" \w+ (\w+)', sub).group(1)
        if shape == 'circle': g = Point(X, Y).buffer(sz[0] / 2)
        else:
            g = affinity.rotate(box(-sz[0] / 2, -sz[1] / 2, sz[0] / 2, sz[1] / 2), -pa, origin=(0, 0)); g = affinity.translate(g, X, Y)
        mexp = re.search(r'\(solder_mask_margin ([-\d.]+)\)', sub); g = g.buffer(max(float(mexp.group(1)) if mexp else 0.05, 0.05))
        if '*.Cu' in lays or '*.Mask' in lays:
            PADS['F.SilkS'].append((g, fp['ref'])); PADS['B.SilkS'].append((g, fp['ref']))
        elif 'F.Mask' in lays or 'F.Cu' in lays: PADS['F.SilkS'].append((g, fp['ref']))
        elif 'B.Mask' in lays or 'B.Cu' in lays: PADS['B.SilkS'].append((g, fp['ref']))
# board-level silk graphics and texts
top_end = len(T)
for kind in ('gr_line', 'gr_rect', 'gr_circle', 'gr_arc', 'gr_poly'):
    for m in re.finditer(r'\n\t\(' + kind + r'[\s\n]', T):
        s = m.start() + 2; e = sexp_end(T, s); gshape(kind, T[s:e], lambda x, y: (x, y), 'board')
for m in re.finditer(r'\n\t\(gr_text "', T):
    s = m.start() + 2; e = sexp_end(T, s); sub = T[s:e]; lay = re.search(r'\(layer "([^"]+)"', sub)
    if not lay or lay.group(1) not in SILK: continue
    at = nums(re.search(r'\(at [^)]*\)', sub).group(0)); sz = re.search(r'\(size ([\d.]+) ([\d.]+)\)', sub); txt = re.match(r'\(gr_text "([^"]*)"', sub).group(1)
    lines = txt.split('\\n'); size = float(sz.group(2)) if sz else 1
    g = text_box(at[0], at[1], at[2] if len(at) > 2 else 0, max(lines, key=len), size, .15)
    g = g.buffer(size * 0.8 * (len(lines) - 1) / 2) if len(lines) > 1 else g
    SILK[lay.group(1)].append((g, 'board', 'gr_text'))
# board outline
edges = []
for m in re.finditer(r'\n\t\(gr_(line|rect|arc|circle|poly)[\s\S]*?\(layer "Edge.Cuts"\)', T):
    s = m.start() + 2; e = sexp_end(T, s); sub = T[s:e]
    if m.group(1) == 'rect':
        p = nums(re.search(r'\(start [^)]*\)', sub).group(0)); q = nums(re.search(r'\(end [^)]*\)', sub).group(0)); edges.append(box(min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1])))
OUT = unary_union(edges) if edges else None
INNER = OUT.buffer(-EDGE) if OUT is not None else None


# ---- labels: json list of {text, x, y, size, ang, side, dx:[..], dy:[..], key}
import uuid as _u
LAB = json.load(open(a.labels))
def legal_new(g, L):
    if INNER is not None and not INNER.contains(g): return False
    gb = g.buffer(MARG)
    for o in [x for x, _, _ in SILK[L]] + [x for x, _ in PADS[L]] + [r['g'] for r in REFS.values() if r['L'] == L and not r.get('hidden')]:
        if o.intersects(gb): return False
    return True
placed = []; LOG = []
for lb in LAB:
    L = 'F.SilkS' if lb.get('side', 'F') == 'F' else 'B.SilkS'
    ok = None
    for size in (lb.get('size', 1.0), 0.8):
        th = 0.15 if size >= 1.0 else 0.12
        for dy in lb.get('dy', [0]):
            for dx in lb.get('dx', [0]):
                for ang in lb.get('angs', [lb.get('ang', 0)]):
                    X, Y = lb['x'] + dx, lb['y'] + dy
                    lines = lb['text'].split('\\n')
                    g = unary_union([text_box(X, Y + i * size * 1.6, ang, ln, size, th) for i, ln in enumerate(lines)])
                    if legal_new(g, L): ok = (X, Y, ang, size, th, g); break
                if ok: break
            if ok: break
        if ok: break
    if not ok:
        LOG.append((lb['key'], lb['text'], 'NOT PLACED')); continue
    X, Y, ang, size, th, g = ok
    SILK[L].append((g, 'board', 'label'))
    mir = ' mirror' if L == 'B.SilkS' else ''
    placed.append('\t(gr_text "%s"\n\t\t(at %.3f %.3f %g)\n\t\t(layer "%s")\n\t\t(uuid "%s")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %g %g)\n\t\t\t\t(thickness %g)\n\t\t\t)\n%s\t\t)\n\t)\n' % (lb['text'], X, Y, ang, L, _u.uuid4(), size, size, th, ('\t\t\t(justify mirror)\n' if mir else '')))
    LOG.append((lb['key'], lb['text'], round(X, 3), round(Y, 3), ang, size))
end = T.rstrip().rfind(')')
T = T[:end] + ''.join(placed) + T[end:]
open(a.out, 'w').write(T)
json.dump(LOG, open(a.log, 'w'), indent=1)
print('placed', sum(1 for l in LOG if l[-1] != 'NOT PLACED'), 'of', len(LOG)); print([l for l in LOG if l[-1] == 'NOT PLACED'])
