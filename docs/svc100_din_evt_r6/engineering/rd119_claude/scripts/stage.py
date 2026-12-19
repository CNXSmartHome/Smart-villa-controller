"""stage.py IN.dsn OUT.dsn KEEPNETS_CSV [fixed.ses]  : drop from the network every net that is not in the keep list
(KEEP/MAINS, GND, +3V3 always kept); if a session is given, its routes are added as FIXED wiring."""
import re, sys
ALWAYS = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4','SW','BST','GND','+3V3'}
t = open(sys.argv[1]).read(); keep = set(sys.argv[3].split(',')) | ALWAYS
def bal(x, i):
    d = 0
    for j in range(i, len(x)):
        if x[j] == '(': d += 1
        elif x[j] == ')':
            d -= 1
            if d == 0: return j + 1
n0 = t.index('  (network\n'); n1 = bal(t, n0 + 2); net = t[n0:n1]
out = []; k = 0; dropped = []
for m in re.finditer(r'\n    \(net ', net):
    pass
parts = []; i = 0
for m in re.finditer(r'\n    \(net "?([^"\s()]+)"?\n', net):
    a = m.start() + 5; e = bal(net, a)
    parts.append((m.group(1), m.start(), e))
newnet = net; 
for name, a, e in reversed(parts):
    if name not in keep: newnet = newnet[:a] + newnet[e:]; dropped.append(name)
t = t[:n0] + newnet + t[n1:]
if len(sys.argv) > 4:
    s = open(sys.argv[4]).read(); ro = s.index('(network_out'); add = []
    for m in re.finditer(r'\n\s*\(net ', s[ro:]):
        a = ro + m.start() + s[ro + m.start():].index('('); e = bal(s, a); blk = s[a:e]
        name = re.match(r'\(net "?([^"\s()]+)"?', blk).group(1)
        if name in ALWAYS: continue
        q = '"%s"' % name if re.search(r'[^A-Za-z0-9_+\-.]', name) else name
        for w in re.finditer(r'\(path (\S+) (\d+)((?:\s+-?\d+)+)\s*\)', blk):
            xy = [str(round(int(v) / 10)) for v in w.group(3).split()]
            add.append('    (wire (path %s %d %s)(net %s)(type fix))' % (w.group(1), round(int(w.group(2)) / 10), ' '.join(xy), q))
        for v in re.finditer(r'\(via ("?Via\[0-3\]_\d+:\d+_um"?)\s+(-?\d+)\s+(-?\d+)', blk):
            add.append('    (via %s %d %d (net %s)(type fix))' % (v.group(1), round(int(v.group(2)) / 10), round(int(v.group(3)) / 10), q))
    i = t.index('  (wiring\n') + len('  (wiring\n'); t = t[:i] + '\n'.join(add) + '\n' + t[i:]
    print('fixed items from session', len(add))
open(sys.argv[2], 'w').write(t); print('dropped nets', len(dropped))
