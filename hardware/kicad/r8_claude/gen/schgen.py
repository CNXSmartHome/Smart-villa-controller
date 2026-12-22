"""Minimal KiCad 7 schematic generator (label-per-pin connectivity).

Design data is given as components with a pin->net map. Every pin gets a short wire stub and a
local net label (or a no-connect flag when the net is None). Library symbols are copied from the
installed KiCad libraries; parts that are not in the library are generated as box symbols from
pin lists. The generator records the intended netlist so the exported KiCad netlist can be
checked against it (see check_netlist.py).
"""
import uuid, json, math, re
import sexpdata
from sexpdata import Symbol as S

import os
LIBDIR = os.environ.get('KICAD_SYMBOL_DIR', '/mnt/user-data/uploads/symbols')  # KiCad 10.0 libs (Mac: /Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols)
_libcache = {}

def U():
    return str(uuid.uuid4())

def _lib(lib):
    if lib not in _libcache:
        _libcache[lib] = sexpdata.loads(open(f'{LIBDIR}/{lib}.kicad_sym').read())
    return _libcache[lib]

def _find(tree, name):
    for e in tree[1:]:
        if isinstance(e, list) and e and e[0] == S('symbol') and e[1] == name:
            return e
    return None

def dumps(x):
    return sexpdata.dumps(x)

class Symdef:
    """A symbol definition: sexp for lib_symbols + pin table {(unit,num): (x,y,angle,name,etype)}"""
    def __init__(self, lib_id, sexp, pins, units):
        self.lib_id, self.sexp, self.pins, self.units = lib_id, sexp, pins, units

def _collect_pins(sym, topname):
    pins = {}
    units = set()
    for e in sym:
        if isinstance(e, list) and e and e[0] == S('symbol'):
            nm = e[1]
            m = re.match(re.escape(topname) + r'_(\d+)_(\d+)$', nm)
            if not m:
                continue
            u, style = int(m.group(1)), int(m.group(2))
            if style == 2:
                continue  # De Morgan alternate body
            for p in e:
                if isinstance(p, list) and p and p[0] == S('pin'):
                    at = [a for a in p if isinstance(a, list) and a[0] == S('at')][0]
                    name = [a for a in p if isinstance(a, list) and a[0] == S('name')][0][1]
                    num = [a for a in p if isinstance(a, list) and a[0] == S('number')][0][1]
                    etype = str(p[1])
                    uu = u if u != 0 else 0
                    pins[(uu, str(num))] = (float(at[1]), float(at[2]), int(at[3]), name, etype)
                    if u:
                        units.add(u)
    return pins, sorted(units) or [1]

def libsym(lib, name):
    tree = _lib(lib)
    sym = _find(tree, name)
    if sym is None:
        raise KeyError(f'{lib}:{name}')
    ext = [e for e in sym if isinstance(e, list) and e and e[0] == S('extends')]
    if ext:
        parent = _find(tree, ext[0][1])
        child_props = {e[1]: e for e in sym if isinstance(e, list) and e and e[0] == S('property')}
        flat = [S('symbol'), name]
        for e in parent[2:]:
            if isinstance(e, list) and e and e[0] == S('property') and e[1] in child_props:
                flat.append(child_props[e[1]])
            elif isinstance(e, list) and e and e[0] == S('symbol'):
                sub = list(e); sub[1] = re.sub('^' + re.escape(parent[1]) + '_', name + '_', sub[1]); flat.append(sub)
            else:
                flat.append(e)
        # child-only properties (e.g. ki_fp_filters) must be kept, or KiCad reports a library mismatch
        pnames = {e[1] for e in parent if isinstance(e, list) and e and e[0] == S('property')}
        extra = [p for k, p in child_props.items() if k not in pnames]
        if extra:
            idx = max(i for i, e in enumerate(flat) if isinstance(e, list) and e and e[0] == S('property')) + 1
            flat[idx:idx] = extra
        sym = flat
    sexp = list(sym)
    sexp[1] = f'{lib}:{name}'
    pins, units = _collect_pins(sym, name)
    return Symdef(f'{lib}:{name}', sexp, pins, units)

def boxsym(name, left, right, top=(), bottom=(), ref='U', width=None):
    """left/right/top/bottom: lists of (number, name, etype) or None for a gap."""
    lib_id = f'CNX:{name}'
    n = max(len(left), len(right), 1)
    pitch = 2.54
    w = width or max(10.16, 2.54 * math.ceil((max([len(p[1]) for p in list(left) + list(right) if p] + [4]) * 1.27 * 2 + 5.08) / 2.54) / 2)
    w = round(w / 2.54) * 2.54
    h = round(((n + 1) * pitch / 2) / 2.54 + 1) * 2.54
    nt = max(len(top), len(bottom), 0)
    if nt:
        w = max(w, round(((nt + 1) * pitch / 2) / 2.54 + 1) * 2.54)
    body = [S('symbol'), f'{name}_0_1',
            [S('rectangle'), [S('start'), -w, h], [S('end'), w, -h],
             [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]], [S('fill'), [S('type'), S('background')]]]]
    pinlist = [S('symbol'), f'{name}_1_1']
    pins = {}
    def add(num, pname, etype, x, y, ang):
        eff = [S('effects'), [S('font'), [S('size'), 1.27, 1.27]]]
        pinlist.append([S('pin'), S(etype), S('line'), [S('at'), x, y, ang], [S('length'), 2.54],
                        [S('name'), pname, eff], [S('number'), str(num), eff]])
        pins[(1, str(num))] = (x, y, ang, pname, etype)
    y0 = (n - 1) * pitch / 2
    for i, p in enumerate(left):
        if p: add(p[0], p[1], p[2], -w - 2.54, round((y0 - i * pitch) / 1.27) * 1.27, 0)
    for i, p in enumerate(right):
        if p: add(p[0], p[1], p[2], w + 2.54, round((y0 - i * pitch) / 1.27) * 1.27, 180)
    x0 = -(nt - 1) * pitch / 2
    for i, p in enumerate(top):
        if p: add(p[0], p[1], p[2], round((x0 + i * pitch) / 1.27) * 1.27, h + 2.54, 270)
    for i, p in enumerate(bottom):
        if p: add(p[0], p[1], p[2], round((x0 + i * pitch) / 1.27) * 1.27, -h - 2.54, 90)
    eff = lambda: [S('effects'), [S('font'), [S('size'), 1.27, 1.27]]]
    effh = lambda: [S('effects'), [S('font'), [S('size'), 1.27, 1.27]], S('hide')]
    sexp = [S('symbol'), lib_id, [S('pin_names'), [S('offset'), 1.016]], [S('in_bom'), S('yes')], [S('on_board'), S('yes')],
            [S('property'), 'Reference', ref, [S('at'), 0, h + 1.27, 0], eff()],
            [S('property'), 'Value', name, [S('at'), 0, -h - 1.27, 0], eff()],
            [S('property'), 'Footprint', '', [S('at'), 0, 0, 0], effh()],
            [S('property'), 'Datasheet', '', [S('at'), 0, 0, 0], effh()],
            body, pinlist]
    return Symdef(lib_id, sexp, pins, [1])

class Part:
    def __init__(self, sd, ref, value, nets, fp='', unit_map=None, fields=None, dnp=False):
        self.sd, self.ref, self.value, self.nets, self.fp = sd, ref, value, nets, fp
        self.fields = fields or {}
        self.dnp = dnp

class Sheet:
    def __init__(self, title, rev, company, paper='A0', project='svc_core'):
        self.title, self.rev, self.company, self.paper, self.project = title, rev, company, paper, project
        self.symdefs = {}
        self.items = []   # sexp items
        self.parts = []
        self.root_uuid = U()
        self.intended = {}  # (ref,pin) -> net or None
        self.counters = {}

    def ref(self, prefix):
        self.counters[prefix] = self.counters.get(prefix, 0) + 1
        return f'{prefix}{self.counters[prefix]}'

    def text(self, x, y, s, size=2.54):
        self.items.append([S('text'), s, [S('at'), x, y, 0],
                           [S('effects'), [S('font'), [S('size'), size, size], S('bold')], [S('justify'), S('left'), S('bottom')]],
                           [S('uuid'), U()]])

    def place(self, sd, ref, value, x, y, nets, fp='', fields=None, unit=1, dnp=False):
        """nets: dict pin_number -> net name or None (no connect). All pins of `unit` (and of power
        units listed via unit=0 entries) must be given."""
        self.symdefs[sd.lib_id] = sd
        if not hasattr(self, 'firstval'): self.firstval = {}
        if ref in self.firstval and self.firstval[ref] != value:
            fields = dict(fields or {}); fields['Function'] = value; value = self.firstval[ref]
        else:
            self.firstval.setdefault(ref, value)
        x = round(x / 2.54) * 2.54; y = round(y / 2.54) * 2.54
        u = U()
        eff = lambda: [S('effects'), [S('font'), [S('size'), 1.27, 1.27]]]
        effh = lambda: [S('effects'), [S('font'), [S('size'), 1.27, 1.27]], S('hide')]
        unit_pins = {num: v for (uu, num), v in sd.pins.items() if uu in (unit, 0)}
        missing = set(unit_pins) - set(nets)
        extra = set(nets) - set(unit_pins)
        if missing or extra:
            raise ValueError(f'{ref} unit {unit}: missing {sorted(missing)} extra {sorted(extra)}')
        props = [[S('property'), 'Reference', ref, [S('at'), x, y - 3.81, 0], eff()],
                 [S('property'), 'Value', value, [S('at'), x, y + 3.81, 0], eff()],
                 [S('property'), 'Footprint', fp, [S('at'), x, y, 0], effh()],
                 [S('property'), 'Datasheet', '~', [S('at'), x, y, 0], effh()]]
        if not fp.startswith('TestPoint') and sd.lib_id.split(':')[-1] not in ('PWR_FLAG',) and not sd.lib_id.startswith('power:'):
            import partdb
            import passive_match
            m = partdb.lookup(value, fp, passive_match.rail_of(nets.values()))
            fields = dict(fields or {})
            if m:
                fields.setdefault('MPN', m['MPN']); fields.setdefault('Manufacturer', m['Manufacturer'])
                if m['LCSC']: fields['LCSC'] = m['LCSC']
            else:
                fields.setdefault('MPN', 'UNASSIGNED')
        for k, v in (fields or {}).items():
            props.append([S('property'), k, v, [S('at'), x, y, 0], effh()])
        pins_sx = [[S('pin'), str(num), [S('uuid'), U()]] for num in sorted(unit_pins)]
        sym = [S('symbol'), [S('lib_id'), sd.lib_id], [S('at'), x, y, 0], [S('unit'), unit],
               [S('in_bom'), S('yes')], [S('on_board'), S('yes')], [S('dnp'), S('yes') if dnp else S('no')],
               [S('uuid'), u]] + props + pins_sx + [
               [S('instances'), [S('project'), self.project,
                                 [S('path'), f'/{self.root_uuid}', [S('reference'), ref], [S('unit'), unit]]]]]
        self.items.append(sym)
        done_points = {}
        for num, (px, py, ang, pname, etype) in unit_pins.items():
            net = nets[num]
            self.intended[(ref, num)] = net
            cx, cy = round((x + px) / 1.27) * 1.27, round((y - py) / 1.27) * 1.27
            key = (round(cx, 2), round(cy, 2))
            if key in done_points:
                if done_points[key] != net:
                    raise ValueError(f'{ref} pin {num}: stacked pin with different net {net} vs {done_points[key]}')
                continue
            done_points[key] = net
            if net is None:
                self.items.append([S('no_connect'), [S('at'), cx, cy], [S('uuid'), U()]])
                continue
            dx, dy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[ang]
            ex, ey = cx + dx * 2.54, cy + dy * 2.54
            self.items.append([S('wire'), [S('pts'), [S('xy'), cx, cy], [S('xy'), ex, ey]],
                               [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('uuid'), U()]])
            la = {(-1, 0): 180, (1, 0): 0, (0, 1): 270, (0, -1): 90}[(dx, dy)]
            just = [S('justify'), S('right'), S('bottom')] if la in (180, 270) else [S('justify'), S('left'), S('bottom')]
            self.items.append([S('label'), net, [S('at'), ex, ey, la], [S('fields_autoplaced')],
                               [S('effects'), [S('font'), [S('size'), 1.0, 1.0]], just], [S('uuid'), U()]])
        self.parts.append((ref, value, fp, fields or {}, sd.lib_id, unit, dnp))
        return ref

    def bbox(self, sd, unit=1):
        xs = [p[0] for (uu, n), p in sd.pins.items() if uu in (unit, 0)] or [0]
        ys = [p[1] for (uu, n), p in sd.pins.items() if uu in (unit, 0)] or [0]
        return min(xs), max(xs), min(ys), max(ys)

    def write_cnx_lib(self, path):
        import os
        libp = os.path.join(os.path.dirname(path), 'CNX.kicad_sym')
        syms = {}
        if os.path.exists(libp):
            old = sexpdata.loads(open(libp).read())
            for e in old[1:]:
                if isinstance(e, list) and e and e[0] == S('symbol'): syms[e[1]] = e
        for sd in self.symdefs.values():
            if sd.lib_id.startswith('CNX:'):
                e = list(sd.sexp); e[1] = sd.lib_id.split(':', 1)[1]; syms[e[1]] = e
        lib = [S('kicad_symbol_lib'), [S('version'), 20220914], [S('generator'), S('kicad_symbol_editor')]] + [syms[k] for k in sorted(syms)]
        open(libp, 'w').write(dumps(lib) + '\n')
        open(os.path.join(os.path.dirname(path), 'sym-lib-table'), 'w').write('(sym_lib_table\n  (version 7)\n  (lib (name "CNX")(type "KiCad")(uri "${KIPRJMOD}/CNX.kicad_sym")(options "")(descr "CNX R8 generated box symbols"))\n)\n')
        pro = path.replace('.kicad_sch', '.kicad_pro')
        if not os.path.exists(pro):
            json.dump({'meta': {'filename': os.path.basename(pro), 'version': 1}}, open(pro, 'w'), indent=2)

    def write(self, path, comments=()):
        self.write_cnx_lib(path)
        tb = [S('title_block'), [S('title'), self.title], [S('date'), '2026-12-21'], [S('rev'), self.rev], [S('company'), self.company]]
        for i, c in enumerate(comments[:9], 1):
            tb.append([S('comment'), i, c])
        sch = [S('kicad_sch'), [S('version'), 20230121], [S('generator'), S('eeschema')], [S('uuid'), self.root_uuid],
               [S('paper'), self.paper], tb,
               [S('lib_symbols')] + [sd.sexp for sd in self.symdefs.values()]] + self.items + [
               [S('sheet_instances'), [S('path'), '/', [S('page'), '1']]]]
        open(path, 'w').write(dumps(sch) + '\n')
        json.dump({f'{r}:{p}': n for (r, p), n in self.intended.items()}, open(path + '.intended.json', 'w'), indent=0, sort_keys=True)
        import csv, collections
        groups = collections.OrderedDict(); seen = set()
        for ref, value, fp, fields, lib_id, unit, dnp in self.parts:
            if ref.startswith('#') or ref in seen: continue
            seen.add(ref)
            key = (value.split(' (')[0], fp, fields.get('LCSC', ''))
            groups.setdefault(key, []).append(ref)
        import os
        bomp = os.path.join(os.path.dirname(path), 'reports', os.path.basename(path).replace('.kicad_sch', '_bom.csv'))
        os.makedirs(os.path.dirname(bomp), exist_ok=True)
        with open(bomp, 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['Qty', 'Value', 'Footprint', 'LCSC', 'References'])
            for (v, fp, l), refs in groups.items():
                w.writerow([len(refs), v, fp.split(':')[-1], l, ' '.join(sorted(refs, key=lambda r: (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r) or 0))))])

class Placer:
    """Simple row placer inside a block rectangle."""
    def __init__(self, sheet, x0, y0, x1, title, row_h=30.48, gap=40.64):
        self.s, self.x0, self.y0, self.x1, self.row_h, self.gap = sheet, x0, y0, x1, row_h, gap
        self.x, self.y = x0, y0 + 12.7
        self.rowmax = 0
        sheet.text(x0, y0, title, 3.0)

    def put(self, sd, ref, value, nets, fp='', fields=None, unit=1, dnp=False):
        xmin, xmax, ymin, ymax = self.s.bbox(sd, unit)
        wl, wr = -xmin + 22, xmax + 22
        h = (ymax - ymin) + 12
        if self.x + wl + wr > self.x1:
            self.x = self.x0; self.y += self.rowmax + 7.62; self.rowmax = 0
        cx = self.x + wl
        cy = self.y + ymax + 5
        self.s.place(sd, ref, value, cx, cy, nets, fp, fields, unit, dnp)
        self.x = cx + wr
        self.rowmax = max(self.rowmax, h)
        return ref

    def bottom(self):
        return self.y + self.rowmax
