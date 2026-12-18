"""norip.py IN OUT : one pass over every open link; route only where no existing copper must be ripped (pure addition)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import neglib as N
N.a.soft = 50.0; N.a.margin = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
T = open(sys.argv[1]).read(); added = []
b = N.load(T)
for net, cs in N.opens(b):
    for _ in range(len(cs) - 1):
        b = N.load(T); cs = N.comps(b, net)
        if len(cs) < 2: break
        cs.sort(key=lambda c: -len(c)); A = cs[-1]; B = [x for c in cs if c is not cs[-1] for x in c]
        r = N.route(b, net, A, B, {})
        if r is None or r[2]: print(net, 'no clean route', flush=True); break
        T = N.apply(T, net, r[0], r[1], set(), *r[3:]); added.append(net); print(net, 'ADDED', len(r[0]), 'segs', len(r[1]), 'vias', flush=True)
open(sys.argv[2], 'w').write(T); print('added', added)
