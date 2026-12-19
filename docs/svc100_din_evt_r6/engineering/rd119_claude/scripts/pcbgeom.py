#!/usr/bin/env python3
"""pcbgeom.py — minimal, self-contained KiCad 10 .kicad_pcb geometry reader for the SVC-100 audits.
Dependencies: Python >= 3.9, shapely >= 2.0 (see requirements.txt). No KiCad install, no /tmp paths.

Provides:
  load(path) -> Board with .pads .tracks .vias .zones .footprints .cu_layers
  connectivity(board) -> union-find components of copper items (electrical, layer-aware)
Pads: real outline (rect / roundrect / circle / oval / trapezoid->bbox / custom->bbox), pad rotation
(absolute, as stored in the file) and footprint position; layers expanded (*.Cu, F&B.Cu).
Vias: copper only on the layers between their two (layers ..) entries in stack order (through, blind, buried).
Zones: uuid, name, net, layers, outline, keepout flags, filled polygons per layer (one polygon per island).
Limitations: arcs are approximated by their chord + width; custom pad primitives use the anchor bbox;
thermal spokes are taken from the fill KiCad wrote into the file (refill in KiCad before auditing).
"""
import re, math, collections
from shapely.geometry import Point, LineString, Polygon, box
from shapely import affinity
from shapely.strtree import STRtree


def blocks(t, head, start=0, end=None):
    """Yield (start, end, text) of top-level-or-nested s-expressions beginning with '(head'."""
    end = len(t) if end is None else end
    i = start
    while True:
        i = t.find('(' + head, i, end)
        if i < 0:
            return
        nxt = t[i + 1 + len(head)]
        if nxt not in ' \n\t)':
            i += 1
            continue
        d = 0; j = i
        while True:
            c = t[j]
            if c == '(':
                d += 1
            elif c == ')':
                d -= 1
                if d == 0:
                    break
            elif c == '"':
                j = t.index('"', j + 1)
            j += 1
        yield i, j + 1, t[i:j + 1]
        i = j + 1


def _f(rx, s, default=None, cast=float):
    m = re.search(rx, s)
    return cast(m.group(1)) if m else default


def _net(s):
    m = re.search(r'\(net (?:\d+ )?"([^"]*)"\)', s)
    return m.group(1) if m else ''


class Item:
    __slots__ = ('kind', 'net', 'layers', 'geom', 'label', 'raw', 'uuid')

    def __init__(self, kind, net, layers, geom, label, raw='', uuid=''):
        self.kind, self.net, self.layers, self.geom, self.label, self.raw, self.uuid = kind, net, layers, geom, label, raw, uuid


class Board:
    pass


def load(path):
    t = open(path, encoding='utf-8').read()
    B = Board(); B.path = path; B.text = t; B.npth = []
    # copper stack order from the board header
    hdr = next(blocks(t, 'layers'))[2]
    B.cu_layers = [m.group(1) for m in re.finditer(r'\(\d+ "([^"]*\.Cu)" (?:signal|power|mixed|jumper)', hdr)]
    order = {'F.Cu': 0, 'B.Cu': 99}
    for k, L in enumerate(B.cu_layers):
        if L.startswith('In'):
            order[L] = int(re.match(r'In(\d+)', L).group(1))
    B.cu_layers = sorted(B.cu_layers, key=lambda L: order.get(L, 50))
    CU = B.cu_layers

    def expand(names):
        out = []
        for L in names:
            if L == '*.Cu':
                out += CU
            elif L == 'F&B.Cu':
                out += ['F.Cu', 'B.Cu']
            elif L in CU:
                out.append(L)
        return list(dict.fromkeys(out))

    B.pads, B.tracks, B.vias, B.zones, B.footprints = [], [], [], [], []
    fp_spans = []
    for s, e, fp in blocks(t, 'footprint'):
        fp_spans.append((s, e))
        lib = re.match(r'\(footprint "([^"]*)"', fp).group(1)
        at = re.search(r'\(at ([-\d.]+) ([-\d.]+)\s*([-\d.]*)\)', fp)
        fx, fy, fr = float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)
        ref = _f(r'\(property "Reference" "([^"]+)"', fp, '?', str)
        side = _f(r'\(layer "([^"]+)"\)', fp, '', str)
        B.footprints.append(dict(ref=ref, lib=lib, x=fx, y=fy, rot=fr, layer=side,
                                 uuid=_f(r'\(uuid "([^"]+)"\)', fp, '', str)))
        for _, _, pd in blocks(fp, 'pad'):
            m = re.match(r'\(pad "([^"]*)" (\w+) (\w+)', pd)
            num, kind, shape = m.groups()
            net = _net(pd)
            a = re.search(r'\(at ([-\d.]+) ([-\d.]+)\s*([-\d.]*)\)', pd)
            px, py, pr = float(a.group(1)), float(a.group(2)), float(a.group(3) or 0)
            sz = re.search(r'\(size ([-\d.]+) ([-\d.]+)\)', pd)
            w, h = float(sz.group(1)), float(sz.group(2))
            lm = re.search(r'\(layers ([^)]*)\)', pd)
            L = expand(re.findall(r'"([^"]+)"', lm.group(1))) if lm else []
            if kind == 'np_thru_hole':
                # RD-115: NPTH drills are routing obstacles on every layer (board hole clearance 0.15 mm)
                dr = re.search(r'\(drill (?:oval )?([-\d.]+)', pd); d = float(dr.group(1)) if dr else min(w, h)
                c0, s0 = math.cos(math.radians(fr)), math.sin(math.radians(fr))
                B.npth.append(Point(fx + px * c0 + py * s0, fy - px * s0 + py * c0).buffer(d / 2, 24))
                continue
            if not L:
                continue
            if shape == 'circle':
                g = Point(0, 0).buffer(w / 2, 24)
            elif shape == 'oval':
                r = min(w, h) / 2
                g = LineString([(-(w / 2 - r), 0), (w / 2 - r, 0)] if w >= h else [(0, -(h / 2 - r)), (0, h / 2 - r)]).buffer(r, 16)
            elif shape == 'roundrect':
                rr = _f(r'\(roundrect_rratio ([-\d.]+)\)', pd, 0.25) * min(w, h)
                g = box(-w / 2 + rr, -h / 2 + rr, w / 2 - rr, h / 2 - rr).buffer(rr, 8) if rr > 0 else box(-w / 2, -h / 2, w / 2, h / 2)
            else:  # rect, trapezoid, custom -> bbox of size
                g = box(-w / 2, -h / 2, w / 2, h / 2)
            # pad angle in the file is absolute; KiCad y axis points down -> rotate by -angle
            g = affinity.rotate(g, -pr, origin=(0, 0))
            c, s_ = math.cos(math.radians(fr)), math.sin(math.radians(fr))
            ax, ay = fx + px * c + py * s_, fy - px * s_ + py * c
            g = affinity.translate(g, ax, ay)
            B.pads.append(Item('pad', net, L, g, '%s.%s' % (ref, num), uuid=_f(r'\(uuid "([^"]+)"\)', pd, '', str)))
    in_fp = lambda i: any(s <= i < e for s, e in fp_spans)
    for s, e, sg in blocks(t, 'segment'):
        if in_fp(s):
            continue
        a = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', sg); b = re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', sg)
        w = _f(r'\(width ([-\d.]+)\)', sg); L = _f(r'\(layer "([^"]+)"\)', sg, '', str)
        g = LineString([(float(a.group(1)), float(a.group(2))), (float(b.group(1)), float(b.group(2)))]).buffer(w / 2, 8)
        B.tracks.append(Item('track', _net(sg), [L], g, 'seg', sg, _f(r'\(uuid "([^"]+)"\)', sg, '', str)))
    for s, e, ar in blocks(t, 'arc'):
        if in_fp(s):
            continue
        pts = [(float(x), float(y)) for x, y in re.findall(r'\((?:start|mid|end) ([-\d.]+) ([-\d.]+)\)', ar)]
        w = _f(r'\(width ([-\d.]+)\)', ar); L = _f(r'\(layer "([^"]+)"\)', ar, '', str)
        B.tracks.append(Item('arc', _net(ar), [L], LineString(pts).buffer(w / 2, 8), 'arc', ar, _f(r'\(uuid "([^"]+)"\)', ar, '', str)))
    for s, e, v in blocks(t, 'via'):
        if in_fp(s):
            continue
        a = re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', v); size = _f(r'\(size ([-\d.]+)\)', v)
        ends = re.findall(r'"([^"]+)"', re.search(r'\(layers ([^)]*)\)', v).group(1))
        i0, i1 = sorted(CU.index(x) for x in ends[:2])
        L = CU[i0:i1 + 1]
        B.vias.append(Item('via', _net(v), L, Point(float(a.group(1)), float(a.group(2))).buffer(size / 2, 16),
                           'via@%s,%s' % (a.group(1), a.group(2)), v, _f(r'\(uuid "([^"]+)"\)', v, '', str)))
    for s, e, z in blocks(t, 'zone'):
        if in_fp(s):
            continue
        zd = dict(uuid=_f(r'\(uuid "([^"]+)"\)', z, '', str), name=_f(r'\(name "([^"]*)"\)', z, '', str), net=_net(z),
                  raw=z, keepout='(keepout' in z)
        lm = re.search(r'\(layers? ([^)]*)\)', z)
        zd['layers'] = expand(re.findall(r'"([^"]+)"', lm.group(1))) if lm else []
        poly = next(blocks(z, 'polygon'), None)
        zd['outline'] = [(float(x), float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', poly[2])] if poly else []
        zd['fills'] = []
        for _, _, fpz in blocks(z, 'filled_polygon'):
            L = _f(r'\(layer "([^"]+)"\)', fpz, '', str)
            pts = [(float(x), float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', fpz)]
            if len(pts) > 2:
                zd['fills'].append((L, Polygon(pts).buffer(0)))
        B.zones.append(zd)
    return B


def connectivity(B):
    """Union-find over all copper items; two items join when they share a copper layer and their copper touches.
    Returns (items, comp_id list)."""
    items = list(B.pads) + list(B.tracks) + list(B.vias)
    for z in B.zones:
        if not z['net']:
            continue
        for k, (L, g) in enumerate(z['fills']):
            items.append(Item('fill', z['net'], [L], g, 'fill:%s:%s:%d' % (z['uuid'][:8], L, k), uuid=z['uuid']))
    par = list(range(len(items)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    bynet = collections.defaultdict(list)
    for i, it in enumerate(items):
        bynet[it.net].append(i)
    for net, idx in bynet.items():
        if not net:
            continue
        geoms = [items[i].geom for i in idx]
        tree = STRtree(geoms)
        for k, i in enumerate(idx):
            for j in tree.query(geoms[k]):
                jj = idx[int(j)]
                if jj <= i:
                    continue
                if set(items[i].layers) & set(items[jj].layers) and geoms[k].intersects(geoms[int(j)]):
                    par[f(i)] = f(jj)
    return items, [f(i) for i in range(len(items))]
