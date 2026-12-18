"""mk_b5.py fan.json B1.dsn OUT.dsn : plane nets removed from routing; every fanout (via + stub) becomes a
netless pin of its own dummy component, which Freerouting treats as an obstacle with normal clearance."""
import json, re, sys
from shapely.geometry import LineString
fan = json.load(open(sys.argv[1]))['fanouts']
t = open(sys.argv[2]).read()
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
for net in ('GND', '+3V3'):
    m = re.search(r'\n    \(net %s\n' % re.escape(net), t)
    a = m.start() + 5; e = bal(t, a); t = t[:m.start()] + t[e:]
for _ in range(3):
    t = re.sub(r'(\(class \S+[^()]*?) (GND|\+3V3)(?=[\s)])', r'\1', t)
s = lambda v: int(round(v * 1000))
imgs, pads, comps = [], [], []
for k, r in enumerate(fan):
    (ax, ay), (vx, vy) = r['a'], r['via']
    # local coords relative to via (DSN y up)
    pg = LineString([(ax - vx, -(ay - vy)), (0, 0)]).buffer(0.15, 4, cap_style=1).exterior.coords
    pads.append('    (padstack FOPS%d\n      (shape (circle F.Cu 600))\n      (shape (circle B.Cu 600))\n      (shape (polygon %s 0 %s))\n      (attach off)\n    )' % (k, r['layer'], ' '.join('%d %d' % (s(x), s(y)) for x, y in pg)))
    imgs.append('    (image FOIMG%d\n      (pin FOPS%d 1 0 0)\n    )' % (k, k))
    comps.append('    (component FOIMG%d\n      (place FO%d %d %d front 0)\n    )' % (k, k, s(vx), -s(vy)))
i = t.index('\n  (placement\n') + len('\n  (placement\n')
t = t[:i] + '\n'.join(comps) + '\n' + t[i:]
i = t.index('\n  (library\n') + len('\n  (library\n')
t = t[:i] + '\n'.join(imgs + pads) + '\n' + t[i:]
open(sys.argv[3], 'w').write(t)
print('fanout components', len(comps))
