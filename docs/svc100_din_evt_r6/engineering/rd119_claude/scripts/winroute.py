#!/usr/bin/env python3
"""winroute.py BOARD OUT --nets A,B [--radius 2.5] [--passes 6] [--unfix extra,nets] [--work DIR]
Bounded rip-up-and-reroute with Freerouting 1.9:
 * every existing copper object of BOARD becomes FIXED wiring in the DSN, except the 'unfix' set:
   the target nets + every routable net whose copper lies within --radius of the straight open-link corridors;
 * Freerouting re-routes only the unfix set (MAINS, buck SW/BST, GND, +3V3 are never unfixed);
 * the session's routes replace the copper of the unfix set in BOARD; all other copper is copied unchanged.
Template DSN: B1.dsn (KiCad 10.0.4 export of the same footprint set); footprint placement is patched from BOARD."""
import sys, re, os, subprocess, argparse, collections, uuid, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbgeom
from shapely.geometry import LineString
from shapely.ops import unary_union, nearest_points

NEVER = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4','SW','BST','GND','+3V3'}
ap = argparse.ArgumentParser()
ap.add_argument('board'); ap.add_argument('out')
ap.add_argument('--nets', default=''); ap.add_argument('--radius', type=float, default=2.5)
ap.add_argument('--passes', type=int, default=6); ap.add_argument('--unfix', default='')
ap.add_argument('--work', default=os.path.join(HERE, '..', 'fr', 'win'))
ap.add_argument('--template', default=os.path.join(HERE, '..', 'fr', 'B1.dsn'))
ap.add_argument('--global_', action='store_true'); ap.add_argument('--in2', action='store_true'); ap.add_argument('--shuffle', type=int, default=0)
ap.add_argument('--six', action='store_true'); ap.add_argument('--fixed', default='')
ap.add_argument('--jar', default=os.path.join(HERE, '..', 'fr', 'fr.jar'))
a = ap.parse_args()
if a.in2:
    sys.exit('RD-114: --in2 is retired (it merged +3V3 into GND and fragmented the In2 plane). In1=GND and In2=+3V3 are planes only.')
os.makedirs(a.work, exist_ok=True)
T = open(a.board).read(); b = pcbgeom.load(a.board)

def bal(x, i):
    d = 0
    for j in range(i, len(x)):
        if x[j] == '(': d += 1
        elif x[j] == ')':
            d -= 1
            if d == 0: return j + 1

# ---- open links and unfix set
items, comp = pcbgeom.connectivity(b)
by = collections.defaultdict(list)
for i, it in enumerate(items): by[it.net].append(i)
targets = set(n for n in a.nets.split(',') if n)
corr = []
for net in targets:
    idx = by[net]; pads = [i for i in idx if items[i].kind == 'pad']
    cs = collections.Counter(comp[i] for i in pads)
    groups = collections.defaultdict(list)
    for i in idx: groups[comp[i]].append(i)
    for c in cs:
        A = unary_union([items[i].geom for i in groups[c]]); B = unary_union([items[i].geom for j, g in groups.items() if j != c for i in g])
        if B.is_empty: continue
        p, q = nearest_points(A, B); corr.append(LineString([p, q]).buffer(a.radius))
zone = unary_union(corr) if corr else None
unfix = set(targets) | set(n for n in a.unfix.split(',') if n)
if zone is not None:
    for it in b.tracks + b.vias:
        if it.net and it.net not in NEVER and it.geom.intersects(zone): unfix.add(it.net)
if a.global_:
    unfix |= {it.net for it in b.tracks + b.vias + b.pads if it.net}
unfix -= NEVER
unfix -= {x for x in a.fixed.split(',') if x}
print('unfix', len(unfix), sorted(unfix))

# ---- DSN
t = open(a.template).read()
t = t.replace('(layer In2.PWR\n      (type signal)', '(layer In2.PWR\n      (type power)')
if a.six:
    # RD-122 six-layer stack: F.Cu / In1.GND / In2.SIG / In3.PWR(+3V3) / In4.GND / B.Cu
    t = t.replace('In2.PWR', 'In2.SIG')
    t = t.replace('(layer In2.SIG\n      (type power)\n      (property\n        (index 2)\n      )\n    )',
                  '(layer In2.SIG\n      (type signal)\n      (property\n        (index 2)\n      )\n    )\n'
                  '    (layer In3.PWR\n      (type power)\n      (property\n        (index 3)\n      )\n    )\n'
                  '    (layer In4.GND\n      (type power)\n      (property\n        (index 4)\n      )\n    )', 1)
    assert '(layer In4.GND' in t
    t = t.replace('(layer B.Cu\n      (type signal)\n      (property\n        (index 3)', '(layer B.Cu\n      (type signal)\n      (property\n        (index 5)', 1)
    t = t.replace('(plane +3V3 (polygon In2.SIG', '(plane +3V3 (polygon In3.PWR', 1)
    m_ = re.search(r'\n    \(plane GND \(polygon In1\.GND[^\n]*(?:\n[^\n(]*)*', t)
    t = t[:m_.end()] + m_.group(0).replace('In1.GND', 'In4.GND') + t[m_.end():]
    # padstack shapes on In1.GND are duplicated on In3.PWR and In4.GND (through pins and vias span all six layers)
    out_, i_ = [], 0
    for mm in re.finditer(r'\(shape \((?:circle|rect|polygon|path|poly) In1\.GND', t):
        if mm.start() < i_: continue
        e_ = bal(t, mm.start()); blk_ = t[mm.start():e_]
        out_.append(t[i_:e_]); out_.append('\n      ' + blk_.replace('In1.GND', 'In3.PWR', 1) + '\n      ' + blk_.replace('In1.GND', 'In4.GND', 1)); i_ = e_
    out_.append(t[i_:]); t = ''.join(out_)
t = t.replace('VBAT VBUS_SN\n      (circuit\n        (use_via "Via[0-3]_800:400_um")', 'VBAT VBUS_SN\n      (circuit\n        (use_via "Via[0-3]_600:300_um")')
t = t.replace(' LAN_3V3 LAN_CS', ' LAN_CS')
t = t.replace('(class POWER +3V3 +5V +5V_PSU GND RLY_5V SW VBUS', '(class PWRHI +5V +5V_PSU RLY_5V\n      (circuit\n        (use_via "Via[0-3]_800:400_um")\n      )\n      (rule\n        (width 800)\n        (clearance 250)\n      )\n    )\n    (class POWER +3V3 GND LAN_3V3 SW VBUS')
i = t.index('(class POWER +3V3'); seg = t[i:]
seg = seg.replace('(use_via "Via[0-3]_800:400_um")', '(use_via "Via[0-3]_600:300_um")', 1).replace('(width 500)', '(width 400)', 1)
t = t[:i] + seg
LOWSP = set('''ARM_B ARM_CX ARM_Q ARM_RC BTN_SET BUCK_EN CC1 CC2 CH_RX CH_TX DI1 DI2 DI3 DI4 DTR EN ETH_INT ETH_RST GATE1 GATE2
 GATE3 GATE4 ILIM IO0 LAN_CT LAN_RST LED_STAT PLS_N PSU_OK PSU_SENSE PULSE Q5B Q6B RLY1_CTRL RLY2_CTRL RLY3_CTRL RLY4_CTRL RLY_ARM
 RLY_INH RLY_INH_A RS485_RX RS485_TX RS_EN RTS SCL SDA U0RXD U0TXD USB_EN VBAT VBUS_SN'''.split())
if a.in2:
    # In2 becomes a signal layer for LOWSP nets only; +3V3 pins/copper are merged into GND (connected through the In1 plane)
    t = t.replace('(layer In2.PWR\n      (type power)', '(layer In2.PWR\n      (type signal)')
    t = re.sub(r'\n    \(plane \+3V3 \(polygon In2\.PWR[^\n]*(\n[^\n(]*)*', '', t)
    n0 = t.index('  (network\n'); n1 = bal(t, n0 + 2); nw = t[n0:n1]
    def netblk(name):
        m = re.search(r'\n    \(net %s\n' % re.escape(name), nw); s0 = m.start() + 5; return m.start(), bal(nw, s0)
    a3, e3 = netblk('"+3V3"' if '(net "+3V3"' in nw else '+3V3'); blk3 = nw[a3:e3]
    pins3 = re.search(r'\(pins([^)]*)\)', blk3).group(1)
    nw = nw[:a3] + nw[e3:]
    ag, eg = netblk('GND'); blkg = nw[ag:eg]
    blkg2 = re.sub(r'\(pins([^)]*)\)', lambda m: '(pins' + m.group(1) + ' ' + pins3.strip() + ')', blkg, count=1)
    nw = nw[:ag] + blkg2 + nw[eg:]
    nw = re.sub(r'(\(class \S+[^()]*?) "?\+3V3"?(?=[\s)])', r'\1', nw)
    # layer restriction: every class F/B only, then a LOWSP class allowed on In2 too
    nw = nw.replace('(circuit\n        (use_via', '(circuit\n        (use_layer F.Cu B.Cu)\n        (use_via')
    for n in LOWSP: nw = re.sub(r'(\(class kicad_default[^()]*?) %s(?=[\s)])' % re.escape(n), r'\1', nw)
    k = nw.rfind('\n  )')
    nw = nw[:k] + '\n    (class LOWSP ' + ' '.join(sorted(LOWSP)) + '\n      (circuit\n        (use_layer F.Cu In2.PWR B.Cu)\n        (use_via "Via[0-3]_600:300_um")\n      )\n      (rule\n        (width 200)\n        (clearance 200)\n      )\n    )' + nw[k:]
    t = t[:n0] + nw + t[n1:]
cc = ''.join('    (class_class (classes FIELD %s) (rule (clearance 300)))\n' % c for c in ('kicad_default', 'POWER', 'PWRHI'))
j = t.index('\n  (wiring\n'); k = t.rfind('\n  )', 0, j); t = t[:k] + '\n' + cc.rstrip('\n') + t[k:]
# placement from board
fpd = {f['ref']: f for f in b.footprints}
def place(m):
    ref = m.group(1); f = fpd.get(ref)
    if not f: return m.group(0)
    side = 'front' if f['layer'] == 'F.Cu' else 'back'
    rot = f['rot'] % 360 if side == 'front' else (f['rot'] + 180) % 360
    rot = int(rot) if abs(rot - round(rot)) < 1e-6 else rot
    return '(place %s %d %d %s %s' % (ref, round(f['x'] * 1000), -round(f['y'] * 1000), side, rot)
t = re.sub(r'\(place (\S+) (-?\d+) (-?\d+) (front|back) ([-\d.]+)', place, t)
# wiring from board
um = lambda v: round(float(v) * 1000)
wires = []
def q(n): return '"%s"' % n if re.search(r'[^A-Za-z0-9_+\-.]', n) else n
for m in re.finditer(r'\n\t\((segment|arc|via)\n', T):
    s0 = m.start() + 2; e = bal(T, s0); blk = T[s0:e]
    net = re.search(r'\(net "([^"]*)"\)', blk); net = net.group(1) if net else ''
    if not net: continue
    if net in unfix: continue
    fix = '(type fix)'
    if a.in2 and net == '+3V3': net = 'GND'
    if m.group(1) == 'via':
        x, y = re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', blk).groups(); sz = float(re.search(r'\(size ([\d.]+)\)', blk).group(1)); dr = float(re.search(r'\(drill ([\d.]+)\)', blk).group(1))
        wires.append('    (via "Via[0-3]_%d:%d_um" %d %d (net %s)%s)' % (round(sz * 1000), round(dr * 1000), um(x), -um(y), q(net), fix))
    else:
        if m.group(1) == 'arc':
            st = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', blk).groups(); md = re.search(r'\(mid ([-\d.]+) ([-\d.]+)\)', blk).groups(); en = re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', blk).groups()
            pts = [st, md, en]
        else:
            pts = [re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', blk).groups(), re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', blk).groups()]
        w = float(re.search(r'\(width ([\d.]+)\)', blk).group(1)); L = re.search(r'\(layer "([^"]+)"\)', blk).group(1)
        L = ({'In1.Cu': 'In1.GND', 'In2.Cu': 'In2.SIG', 'In3.Cu': 'In3.PWR', 'In4.Cu': 'In4.GND'} if a.six else {'In1.Cu': 'In1.GND', 'In2.Cu': 'In2.PWR'}).get(L, L)
        wires.append('    (wire (path %s %d %s)(net %s)%s)' % (L, round(w * 1000), ' '.join('%d %d' % (um(x), -um(y)) for x, y in pts), q(net), fix))
if a.shuffle:
    import random
    n0 = t.index('  (network\n'); n1 = bal(t, n0 + 2); nw = t[n0:n1]
    blks = []; pos = []
    for mm in re.finditer(r'\n    \(net ', nw):
        s0 = mm.start() + 5; e = bal(nw, s0); blks.append(nw[s0:e]); pos.append((mm.start(), e))
    head = nw[:pos[0][0]]; tail = nw[pos[-1][1]:]
    random.Random(a.shuffle).shuffle(blks)
    t = t[:n0] + head + ''.join('\n    ' + x for x in blks) + tail + t[n1:]
w0 = t.index('  (wiring'); w1 = bal(t, w0 + 2)
t = t[:w0] + '  (wiring\n' + '\n'.join(wires) + '\n  )' + t[w1:]
dsn = os.path.join(a.work, 'win.dsn'); ses = os.path.join(a.work, 'win.ses')
open(dsn, 'w').write(t)
if os.path.exists(ses): os.remove(ses)
r = subprocess.run(['xvfb-run', '-a', 'timeout', os.environ.get('FR_TIMEOUT', '1500'), 'java', '-jar', a.jar, '-de', dsn, '-do', ses, '-mp', str(a.passes), '-mt', '1'],
                   stdout=open(os.path.join(a.work, 'fr.log'), 'w'), stderr=subprocess.STDOUT)
if not os.path.exists(ses): print('NO SES'); sys.exit(2)
# ---- merge
s = open(ses).read(); res_um = float(re.search(r'\(resolution um (\d+)\)', s).group(1)); sc = lambda v: float(v) / res_um / 1000.0
out = []; i = 0; pat = re.compile(r'\n\t\((segment|arc|via)\n'); removed = 0
while True:
    m = pat.search(T, i)
    if not m: out.append(T[i:]); break
    s0 = m.start() + 2; e = bal(T, s0); blk = T[s0:e]; net = re.search(r'\(net "([^"]*)"\)', blk)
    out.append(T[i:m.start()])
    if net and net.group(1) in unfix: removed += 1
    else: out.append(T[m.start():e])
    i = e
T2 = ''.join(out); new = []
LAY = {'F.Cu': 'F.Cu', 'B.Cu': 'B.Cu', 'In1.GND': 'In1.Cu', 'In2.PWR': 'In2.Cu', 'In2.SIG': 'In2.Cu', 'In3.PWR': 'In3.Cu', 'In4.GND': 'In4.Cu'}
ro = s.index('(network_out')
for m in re.finditer(r'\n\s*\(net ', s[ro:]):
    a0 = ro + m.start() + s[ro + m.start():].index('('); e = bal(s, a0); blk = s[a0:e]
    name = re.match(r'\(net "?([^"\s()]+)"?', blk).group(1)
    if name not in unfix: continue
    for w in re.finditer(r'\(path (\S+) (\d+)((?:\s+-?\d+)+)\s*\)', blk):
        L, W, xy = LAY[w.group(1)], sc(w.group(2)), [sc(v) for v in w.group(3).split()]
        pts = [(xy[j], -xy[j + 1]) for j in range(0, len(xy), 2)]
        for p, q2 in zip(pts, pts[1:]):
            if abs(p[0] - q2[0]) + abs(p[1] - q2[1]) < 0.002: continue
            new.append('\t(segment\n\t\t(start %.6g %.6g)\n\t\t(end %.6g %.6g)\n\t\t(width %.6g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (p[0], p[1], q2[0], q2[1], W, L, name, uuid.uuid4()))
    for v in re.finditer(r'\(via "?Via\[0-3\]_(\d+):(\d+)_um"?\s+(-?\d+)\s+(-?\d+)', blk):
        new.append('\t(via\n\t\t(at %.6g %.6g)\n\t\t(size %g)\n\t\t(drill %g)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (sc(v.group(3)), -sc(v.group(4)), int(v.group(1)) / 1000, int(v.group(2)) / 1000, name, uuid.uuid4()))
k = T2.find('\n\t(zone') + 1
T2 = T2[:k] + ''.join(new) + T2[k:]
open(a.out, 'w').write(T2)
print('removed', removed, 'added', len(new), '->', a.out)
