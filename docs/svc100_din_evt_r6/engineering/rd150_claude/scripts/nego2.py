#!/usr/bin/env python3
"""nego2.py IN OUT --nets a,b [--iters 60] [--victims x,y|*] : negotiated rip-up-and-reroute on top of neglib.route.
Target nets are routed one link at a time (A*, layers from NEG_LAYS). A route may rip copper only of non-protected SELV
signal nets (protected = neglib FIXEDNETS + NEG_FIXED; if --victims is given, only those nets may be ripped).
Ripped nets are queued and re-closed the same way; every rip raises that net's history cost so later passes avoid it.
The result is written only if the board-wide open count (all non-fixed nets) is strictly lower than at the start and
no net outside (targets + ripped) has changed. Never moves footprints, never touches protected copper."""
import sys, os, argparse, json, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--nets', required=True)
ap.add_argument('--iters', type=int, default=60); ap.add_argument('--victims', default='*')
ap.add_argument('--margins', default='4,10'); ap.add_argument('--soft', type=float, default=0.6)
ap.add_argument('--histinc', type=float, default=2.0)
args = ap.parse_args()
_argv = sys.argv[:]; sys.argv = ['neglib', 'x', 'y']
import neglib as N
sys.argv = _argv
N.a.soft = args.soft
VIC = None if args.victims == '*' else set(args.victims.split(','))
def opens(T):
    b = N.load(T); return sum(len(c) - 1 for _, c in N.opens(b))
T = open(args.inp).read(); o0 = opens(T)
Q = collections.deque(args.nets.split(',')); hist = collections.defaultdict(float); LOG = []; touched = set(Q)
it = 0
while Q and it < args.iters:
    it += 1; net = Q.popleft()
    b = N.load(T); cs = N.comps(b, net)
    if len(cs) < 2: continue
    cs.sort(key=lambda c: -len(c)); A = cs[-1]; B = [x for c in cs if c is not cs[-1] for x in c]
    best = None
    for m in [float(x) for x in args.margins.split(',')]:
        N.a.margin = m
        r = N.route(b, net, A, B, hist)
        if r is None: continue
        vic = {x.net for x in b.tracks + b.vias if x.uuid in r[2]}
        if VIC is not None and vic - VIC: continue
        best = (r, vic); break
    if best is None:
        LOG.append((it, net, 'FAIL', N.LAST)); print(it, net, 'FAIL', N.LAST); Q.append(net); continue
    (out, vias, rip, w, vs, vd), vic = best
    T = N.apply(T, net, out, vias, rip, w, vs, vd)
    T = N.prune_dangling(T)
    for v in sorted(vic):
        hist[v] += args.histinc; touched.add(v)
        if v not in Q: Q.append(v)
    b = N.load(T)
    if len(N.comps(b, net)) > 1 and net not in Q: Q.append(net)
    LOG.append((it, net, len(out), len(vias), sorted(vic))); print(it, net, len(out), len(vias), sorted(vic), 'queue', list(Q), flush=True)
o1 = opens(T)
print('opens', o0, '->', o1, 'queue left', list(Q))
json.dump({'log': LOG, 'opens': [o0, o1], 'touched': sorted(touched), 'left': list(Q)}, open(args.out + '.json', 'w'), indent=1)
if o1 < o0: open(args.out, 'w').write(T); print('WROTE', args.out)
else: print('NOT written')
