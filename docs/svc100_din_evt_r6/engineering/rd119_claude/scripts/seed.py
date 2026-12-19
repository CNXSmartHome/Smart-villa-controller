"""seed.py IN.dsn ROUTED.ses OUT.dsn : copy the session's routes (non-KEEP nets) into the DSN wiring as normal
(unfixed) wires/vias, so Freerouting continues from that state; adds FIELD class-pair clearance rules."""
import re, sys
KEEP = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4','SW','BST'}
t = open(sys.argv[1]).read(); s = open(sys.argv[2]).read()
def bal(x, i):
    d = 0
    for j in range(i, len(x)):
        if x[j] == '(': d += 1
        elif x[j] == ')':
            d -= 1
            if d == 0: return j + 1
ro = s.index('(network_out'); add = []
for m in re.finditer(r'\n\s*\(net ', s[ro:]):
    a = ro + m.start() + s[ro + m.start():].index('('); e = bal(s, a); blk = s[a:e]
    name = re.match(r'\(net "?([^"\s()]+)"?', blk).group(1)
    if name in KEEP: continue
    q = '"%s"' % name if re.search(r'[^A-Za-z0-9_+\-.]', name) else name
    for w in re.finditer(r'\(path (\S+) (\d+)((?:\s+-?\d+)+)\s*\)', blk):
        xy = [int(v) // 10 for v in w.group(3).split()]
        add.append('    (wire (path %s %d %s)(net %s))' % (w.group(1), int(w.group(2)) // 10, ' '.join(map(str, xy)), q))
    for v in re.finditer(r'\(via ("?Via\[0-3\]_\d+:\d+_um"?)\s+(-?\d+)\s+(-?\d+)', blk):
        add.append('    (via %s %d %d (net %s))' % (v.group(1), int(v.group(2)) // 10, int(v.group(3)) // 10, q))
i = t.index('  (wiring\n') + len('  (wiring\n')
t = t[:i] + '\n'.join(add) + '\n' + t[i:]
# class-pair clearances: FIELD needs 0.3 mm to everything
cc = ''.join('    (class_class (classes FIELD %s) (rule (clearance 300)))\n' % c for c in ('kicad_default', 'POWER', 'PWRHI'))
j = t.index('\n  (wiring\n')
k = t.rfind('\n  )', 0, j)   # end of network section
t = t[:k] + '\n' + cc.rstrip('\n') + t[k:]
open(sys.argv[3], 'w').write(t); print('seeded items', len(add))
