"""R7E RD-171: compare every board footprint flagged lib_footprint_mismatch with its svc_din library copy.
Normalises KiCad's bottom-side storage and tests two hypotheses for B-side parts:
  KICAD  : board local = library flipped the KiCad way (local Y mirrored), pad angle = fp_rot - lib_angle
  XMIRROR: board local = library mirrored in local X (non-KiCad convention, = KiCad flip + 180 deg)
Reports per footprint which hypothesis matches pads and graphics, plus every remaining difference
(pad size/shape/drill/mask/paste/zone_connect/rratio, layers, 3D model, attributes, graphics)."""
import sys, json, re, math, collections
sys.path.insert(0, '.'); import sx
brd, drcj, libdir, out = sys.argv[1:5]
B = sx.parse(open(brd).read())
v = json.load(open(drcj))['violations']
flag = [(re.search(r"Footprint '([^']+)'", x['message']).group(1), x['location']['x'], x['location']['y']) for x in v if x['type'] == 'lib_footprint_mismatch']
fps = sx.kids(B, 'footprint')
def at(n):
    a = sx.kid(n, 'at'); return float(a[1]), float(a[2]), float(a[3]) if len(a) > 3 else 0.0
def ref(fp):
    for p in sx.kids(fp, 'property'):
        if sx.val(p[1]) == 'Reference': return sx.val(p[2])
def r4(x): return round(float(x) + 0.0, 4)
FLIP = lambda L: L.replace('F.', '#').replace('B.', 'F.').replace('#', 'B.')
def padset(fp, side, mode, rot):
    """returns normalised pad tuples in library frame"""
    S = []
    for p in sx.kids(fp, 'pad'):
        num = sx.val(p[1]); typ = p[2]; shp = p[3]
        x, y, a = at(p)
        if side == 'B':
            if mode == 'KICAD': y = -y; a = -(a - rot)
            elif mode == 'XMIRROR': x = -x; a = -(a - rot)
            else: a = a - rot
        else: a = a - rot
        sz = sx.kid(p, 'size'); w, h = float(sz[1]), float(sz[2])
        a = a % 180 if shp in ('rect', 'roundrect', 'oval', 'circle', 'trapezoid') else a % 360
        if shp == 'circle': a = 0
        if abs(a - 180) < 1e-6: a = 0
        dr = sx.kid(p, 'drill'); drill = tuple(x for x in dr[1:] if not isinstance(x, list)) if dr else None
        lay = sorted(sx.val(x) for x in sx.kid(p, 'layers')[1:])
        if side == 'B': lay = sorted(FLIP(l) for l in lay)
        extra = {}
        for k in ('roundrect_rratio', 'solder_mask_margin', 'solder_paste_margin', 'solder_paste_margin_ratio', 'clearance', 'zone_connect', 'thermal_bridge_width', 'thermal_gap', 'remove_unused_layers', 'keep_end_layers', 'chamfer_ratio'):
            q = sx.kid(p, k)
            if q is not None: extra[k] = q[1] if len(q) > 1 else True
        S.append((num, typ, shp, r4(x), r4(y), round(a, 3), r4(w), r4(h), drill, tuple(lay), tuple(sorted(extra.items()))))
    return sorted(S, key=str)
def gfx(fp, side, mode):
    G = collections.Counter()
    for k in ('fp_line', 'fp_rect', 'fp_circle', 'fp_arc', 'fp_poly'):
        for g in sx.kids(fp, k):
            L = sx.val(sx.kid(g, 'layer')[1])
            if side == 'B': L = FLIP(L)
            pts = []
            for kk in ('start', 'mid', 'end', 'center'):
                q = sx.kid(g, kk)
                if q is not None:
                    x, y = float(q[1]), float(q[2])
                    if side == 'B': x, y = ((x, -y) if mode == 'KICAD' else (-x, y) if mode == 'XMIRROR' else (x, y))
                    pts.append((r4(x), r4(y)))
            if k in ('fp_line',): pts = sorted(pts)
            G[(k, L, tuple(pts))] += 1
    return G
def models(fp): return sorted(sx.val(m[1]) for m in sx.kids(fp, 'model'))
def attrs(fp):
    a = sx.kid(fp, 'attr'); return sorted(a[1:]) if a else []
def fpprops(fp):
    o = {}
    for k in ('zone_connect', 'solder_mask_margin', 'solder_paste_margin', 'clearance', 'net_tie_pad_groups', 'private_layers', 'duplicate_pad_numbers_are_jumpers'):
        q = sx.kid(fp, k)
        if q is not None: o[k] = q[1:]
    return o
def usertext(fp, side):
    o = []
    for t in sx.kids(fp, 'fp_text'):
        L = sx.val(sx.kid(t, 'layer')[1]); o.append((t[1], sx.val(t[2]), FLIP(L) if side == 'B' else L))
    return sorted(o)
res = []
used = set()
for name, mx, my in flag:
    cand = [f for f in fps if sx.val(f[1]).split(':')[-1] == name]
    f = min(cand, key=lambda f: math.dist(at(f)[:2], (mx, my)))
    used.add(id(f))
    side = 'B' if sx.val(sx.kid(f, 'layer')[1]) == 'B.Cu' else 'F'
    L = sx.parse(open('%s/%s.kicad_mod' % (libdir, name)).read())
    x, y, rot = at(f)
    lp = padset(L, 'F', None, 0); lg = gfx(L, 'F', None)
    row = dict(ref=ref(f), footprint=name, side=side, at=[x, y, rot])
    modes = ['KICAD', 'XMIRROR'] if side == 'B' else ['TOP']
    best = None
    for m in modes:
        bp = padset(f, side, m, rot); bg = gfx(f, side, m)
        score = (sum(1 for p in bp if p not in lp) + sum(1 for p in lp if p not in bp), sum(((bg - lg) + (lg - bg)).values()))
        if best is None or score < best[0]: best = (score, m, bp, bg)
    score, m, bp, bg = best
    row['frame'] = m
    # pad differences, ignoring nothing
    dp = [('board', p) for p in bp if p not in lp] + [('lib', p) for p in lp if p not in bp]
    # classify pad differences field by field (match by pad number)
    byn = collections.defaultdict(dict)
    for src, p in dp: byn[p[0]].setdefault(src, []).append(p)
    fields = ['num', 'type', 'shape', 'x', 'y', 'angle', 'w', 'h', 'drill', 'layers', 'extra']
    pdiff = collections.Counter()
    for n, d in byn.items():
        for a_, b_ in zip(d.get('board', []), d.get('lib', [])):
            for i, k in enumerate(fields):
                if a_[i] != b_[i]: pdiff[k] += 1
        if len(d.get('board', [])) != len(d.get('lib', [])): pdiff['pad count'] += 1
    row['pad_field_diffs'] = dict(pdiff)
    row['pad_examples'] = [(s, list(map(str, p))) for s, p in dp[:4]]
    row['graphics_diff'] = sum(((bg - lg) + (lg - bg)).values())
    row['graphics_layers_board'] = sorted({k[1] for k in bg}); row['graphics_layers_lib'] = sorted({k[1] for k in lg})
    row['models_board'] = models(f); row['models_lib'] = models(L)
    row['attr_board'] = attrs(f); row['attr_lib'] = attrs(L)
    row['fp_props_board'] = fpprops(f); row['fp_props_lib'] = fpprops(L)
    row['usertext_board'] = usertext(f, side); row['usertext_lib'] = usertext(L, 'F')
    causes = []
    if side == 'B' and m == 'XMIRROR': causes.append('B-side stored X-mirrored (non-KiCad flip; = KiCad flip + 180 deg)')
    if pdiff: causes.append('pad fields differ: ' + ','.join(sorted(pdiff)))
    if row['graphics_diff']: causes.append('graphics differ (%d items)' % row['graphics_diff'])
    if [mm.split('/')[-1] for mm in row['models_board']] != [mm.split('/')[-1] for mm in row['models_lib']]: causes.append('3D model reference differs')
    ab = [a for a in row['attr_board'] if a != 'dnp']; al = row['attr_lib']
    if ab != al: causes.append('attributes differ %s vs %s' % (ab, al))
    if row['fp_props_board'] != row['fp_props_lib']: causes.append('footprint-level settings differ')
    if [(t[0], t[1]) for t in row['usertext_board']] != [(t[0], t[1]) for t in row['usertext_lib']]: causes.append('fp_text differs')
    row['causes'] = causes or ['no difference isolated by this script']
    res.append(row)
json.dump(res, open(out, 'w'), indent=1)
c = collections.Counter()
for r in res:
    for k in r['causes']: c[re.sub(r'\(\d+ items\)', '(n)', k)] += 1
print('flagged', len(res)); [print(' %4d  %s' % (n, k)) for k, n in c.most_common()]
