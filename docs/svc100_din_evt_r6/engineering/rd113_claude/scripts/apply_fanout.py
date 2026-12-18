#!/usr/bin/env python3
"""apply_fanout.py fan.json IN.dsn OUT.dsn  -> adds fanout stubs+vias as fixed wiring to the DSN
   apply_fanout.py fan.json --kicad OUT_SNIPPET.txt -> KiCad segment/via text"""
import json, sys, uuid
f = json.load(open(sys.argv[1]))['fanouts']
if sys.argv[2] == '--kicad':
    out = []
    for r in f:
        (ax, ay), (vx, vy) = r['a'], r['via']
        out.append('\t(segment\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n\t\t(width 0.3)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (ax, ay, vx, vy, r['layer'], r['net'], uuid.uuid4()))
        out.append('\t(via\n\t\t(at %.4f %.4f)\n\t\t(size 0.6)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n' % (vx, vy, r['net'], uuid.uuid4()))
    open(sys.argv[3], 'w').write(''.join(out)); print('kicad items', len(out))
else:
    t = open(sys.argv[2]).read()
    L = {'F.Cu': 'F.Cu', 'B.Cu': 'B.Cu'}
    s = lambda v: int(round(v * 1000))
    add = []
    for r in f:
        (ax, ay), (vx, vy) = r['a'], r['via']
        add.append('    (wire (path %s 300  %d %d  %d %d)(net %s)(type fix))' % (L[r['layer']], s(ax), -s(ay), s(vx), -s(vy), r['net']))
        add.append('    (via "Via[0-3]_600:300_um" %d %d (net %s)(type fix))' % (s(vx), -s(vy), r['net']))
    i = t.index('  (wiring\n') + len('  (wiring\n')
    t = t[:i] + '\n'.join(add) + '\n' + t[i:]
    open(sys.argv[3], 'w').write(t); print('dsn items', len(add))
