#!/usr/bin/env python3
"""ses2kicad.py BASE.kicad_pcb ROUTED.ses OUT.kicad_pcb
Builds OUT = BASE with every track/via of a non-KEEP net removed, plus the routed copper of non-KEEP nets
taken from the Freerouting session. KEEP-net copper (MAINS + buck SW/BST) is copied from BASE byte-for-byte."""
import re, sys, uuid
KEEP = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4','SW','BST'}
LAY = {'F.Cu':'F.Cu','B.Cu':'B.Cu','In1.GND':'In1.Cu','In2.PWR':'In2.Cu'}
base, ses, out = sys.argv[1:4]
NORIP = len(sys.argv) > 4 and sys.argv[4] == '--norip'
t = open(base).read()
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
# remove non-KEEP top-level segments/arcs/vias
keep_parts = []; k = 0; removed = 0
for m in re.finditer(r'\n\t\((segment|arc|via)\n', t):
    pass
res = []; i = 0
pat = re.compile(r'\n\t\((segment|arc|via)\n')
while True:
    m = pat.search(t, i)
    if not m: res.append(t[i:]); break
    a = m.start() + 2; e = bal(t, a)
    blk = t[a:e]; net = re.search(r'\(net "([^"]*)"\)', blk)
    res.append(t[i:m.start()])
    if NORIP or (net and net.group(1) in KEEP): res.append(t[m.start():e])
    else: removed += 1
    i = e
t = ''.join(res)
s = open(ses).read()
res_um = float(re.search(r'\(resolution um (\d+)\)', s).group(1))
sc = lambda v: float(v) / res_um / 1000.0  # -> mm
new = []; nseg = nvia = 0
net_re = re.compile(r'\(net "?([^"\s()]+)"?')
ro = s.index('(network_out')
pos = ro + 1
for m in re.finditer(r'\n\s*\(net ', s[ro:]):
    a = ro + m.start() + s[ro + m.start():].index('('); e = bal(s, a); blk = s[a:e]
    name = net_re.match(blk).group(1)
    if name in KEEP: continue
    for w in re.finditer(r'\(path (\S+) (\d+)((?:\s+-?\d+)+)\s*\)', blk):
        L, W, xy = LAY[w.group(1)], sc(w.group(2)), [sc(v) for v in w.group(3).split()]
        pts = [(xy[j], -xy[j + 1]) for j in range(0, len(xy), 2)]
        for p, q in zip(pts, pts[1:]):
            if abs(p[0]-q[0]) + abs(p[1]-q[1]) < 0.002: continue
            new.append('\t(segment\n\t\t(start %.6g %.6g)\n\t\t(end %.6g %.6g)\n\t\t(width %.6g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (p[0], p[1], q[0], q[1], W, L, name, uuid.uuid4())); nseg += 1
    for v in re.finditer(r'\(via "?Via\[0-3\]_(\d+):(\d+)_um"?\s+(-?\d+)\s+(-?\d+)', blk):
        size, drill, x, y = int(v.group(1)) / 1000, int(v.group(2)) / 1000, sc(v.group(3)), -sc(v.group(4))
        new.append('\t(via\n\t\t(at %.6g %.6g)\n\t\t(size %g)\n\t\t(drill %g)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (x, y, size, drill, name, uuid.uuid4())); nvia += 1
# insert before first zone (or before final paren)
idx = t.find('\n\t(zone')
idx = idx + 1 if idx >= 0 else t.rstrip().rfind(')')
t = t[:idx] + ''.join(new) + t[idx:]
open(out, 'w').write(t)
print('removed', removed, 'new segments', nseg, 'new vias', nvia)
