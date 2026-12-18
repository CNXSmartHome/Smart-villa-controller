import json, re, sys
MARGIN = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2
fan = json.load(open(sys.argv[1]))['fanouts']
t = open(sys.argv[2]).read()
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
# remove plane nets from network
for net in ('GND', '+3V3'):
    m = re.search(r'\n    \(net %s\n' % re.escape(net), t)
    a = m.start() + 5; e = bal(t, a); t = t[:m.start()] + t[e:]
t = re.sub(r'(\(class \S+[^()]*?) (GND|\+3V3)(?=[\s)])', r'\1', t)
t = re.sub(r'(\(class \S+[^()]*?) (GND|\+3V3)(?=[\s)])', r'\1', t)
s = lambda v: int(round(v * 1000))
ko = []
for r in fan:
    (ax, ay), (vx, vy) = r['a'], r['via']
    for L in ('F.Cu', 'B.Cu'):
        ko.append('    (keepout "" (circle %s %d %d %d))' % (L, s(0.6 + 2 * MARGIN), s(vx), -s(vy)))
    from shapely.geometry import LineString
    pg = LineString([(ax, -ay), (vx, -vy)]).buffer(0.15 + MARGIN, 4, cap_style=1).exterior.coords
    ko.append('    (keepout "" (polygon %s 0 %s))' % (r['layer'], ' '.join('%d %d' % (s(x), s(y)) for x, y in pg)))
i = t.index('\n    (via "Via[0-3]')
t = t[:i] + '\n' + '\n'.join(ko) + t[i:]
open(sys.argv[3], 'w').write(t)
print('keepouts', len(ko), 'GND in network', '(net GND' in t)
