#!/usr/bin/env python3
"""loop.py IN OUT --rounds N [--maxrip 4] [--margins 4,10,18] : RD-123 negotiated completion on F.Cu/In2.Cu/B.Cu.
Each round: every open link of every non-fixed net is tried, short gaps first. A route may rip at most --maxrip other
SELV items; ripped nets get a growing history cost (PathFinder-style) so that ping-pong between two nets dies out.
NEG_FIXED nets (accepted blocks) are hard. The best board (fewest open links) is kept and written to OUT, with
OUT.json logging every round. Inner plane layers (In1/In3/In4) are never routed."""
import sys, os, json, argparse, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--rounds', type=int, default=6); ap.add_argument('--maxrip', type=int, default=4)
ap.add_argument('--margins', default='4,10,18'); ap.add_argument('--soft', type=float, default=0.15)
ap.add_argument('--skip', default='USB_DP,USB_DM')
args = ap.parse_args()
_argv = sys.argv[:]; sys.argv = ['neglib', 'x', 'y']
import neglib as N
sys.argv = _argv
N.a.soft = args.soft
skip = set(args.skip.split(','))
T = open(args.inp).read(); hist = collections.Counter()
def opens(T):
    b = N.load(T); out = []
    for net in sorted({p.net for p in b.pads if p.net}):
        if net in N.FIXEDNETS or net in skip: continue
        cs = N.comps(b, net)
        if len(cs) > 1: out.append(net)
    return b, out
def count(T):
    b = N.load(T); n = 0
    for net in sorted({p.net for p in b.pads if p.net}):
        if net in N.FIXEDNETS or net in skip: continue
        n += len(N.comps(b, net)) - 1
    return n
best = (count(T), T); log = []
print('start open links', best[0], flush=True)
margins = [float(x) for x in args.margins.split(',')]
for r in range(args.rounds):
    b, nets = opens(T)
    for net in nets:
        for _ in range(6):
            b = N.load(T); cs = N.comps(b, net)
            if len(cs) < 2: break
            cs.sort(key=lambda c: (len([x for x in c if x.kind == 'pad']), len(c)))
            A = cs[0]; Bs = [x for c in cs[1:] for x in c]; ok = False
            for m in margins:
                N.a.margin = m
                res = N.route(b, net, A, Bs, dict(hist))
                if res is None: continue
                out, vias, rip, w, vs, vd = res
                if len(rip) > args.maxrip: continue
                vic = sorted({x.net for x in b.tracks + b.vias if x.uuid in rip})
                for v in vic: hist[v] += 3
                T = N.apply(T, net, out, vias, rip, w, vs, vd); ok = True
                log.append({'round': r, 'net': net, 'ripped': vic}); break
            if not ok:
                log.append({'round': r, 'net': net, 'failed': sorted(x.label for x in A if x.kind == 'pad')}); break
    T = N.prune_dangling(T)
    n = count(T)
    print('round', r, 'open links', n, flush=True)
    if n < best[0]:
        best = (n, T); open(args.out, 'w').write(T)   # checkpoint every improving round
    if n == 0: break
open(args.out, 'w').write(best[1])
json.dump({'best_open': best[0], 'log': log}, open(args.out + '.json', 'w'), indent=1)
print('best', best[0])
