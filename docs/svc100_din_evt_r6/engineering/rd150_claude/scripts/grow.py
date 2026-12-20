#!/usr/bin/env python3
"""grow.py IN OUT --order a,b --rip x,y [--maxrip 10] : repeated seqtry. Each attempt rips the --rip nets completely and
closes --order nets one link at a time with NO rip-up. When a net cannot be closed, the nets its cheapest route would
cross are added to the rip set (and to the end of the order) and the attempt restarts from IN. Protected nets
(neglib FIXEDNETS + NEG_FIXED) are never ripped. Stops on success or when the rip set would exceed --maxrip."""
import sys, os, argparse, json, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--rip', default=''); ap.add_argument('--order', required=True)
ap.add_argument('--margins', default='4,10,16'); ap.add_argument('--soft', type=float, default=200)
ap.add_argument('--maxrip', type=int, default=10)
args = ap.parse_args()
_argv = sys.argv[:]; sys.argv = ['neglib', 'x', 'y']
import neglib as N
sys.argv = _argv
N.a.soft = args.soft
T0 = open(args.inp).read()
rip = [x for x in args.rip.split(',') if x]; order = [x for x in args.order.split(',') if x]
for x in rip:
    if x not in order: order.append(x)
HIST = []; SEEN = set()
def attempt(rip, order):
    T = T0
    if rip:
        b = N.load(T); T = N.apply(T, '', [], [], {x.uuid for x in b.tracks + b.vias if x.net in rip}, 0, 0, 0)
    for net in order:
        for _ in range(14):
            b = N.load(T); cs = N.comps(b, net)
            if len(cs) < 2: break
            cs.sort(key=lambda c: (len([x for x in c if x.kind == 'pad']), len(c))); A = cs[0]; B = [x for c in cs[1:] for x in c]
            got = None; need = None
            for m in [float(x) for x in args.margins.split(',')]:
                N.a.margin = m
                r = N.route(b, net, A, B, {})
                if r is None: continue
                if not r[2]: got = r; break
                nn = sorted({x.net for x in b.tracks + b.vias if x.uuid in r[2]})
                if need is None or len(nn) < len(need): need = nn
            if got is None: return None, net, need
            T = N.apply(T, net, *got[:2], got[2], *got[3:])
    return T, None, None
t0 = time.time()
while True:
    T, fnet, need = attempt(rip, order)
    HIST.append({'rip': list(rip), 'order': list(order), 'fail': fnet, 'need': need, 't': round(time.time() - t0)})
    print(HIST[-1], flush=True)
    if T is not None:
        T = N.prune_dangling(T); open(args.out, 'w').write(T); print('OK WROTE', args.out); break
    if not need: print('STOP: no route at all for', fnet); break
    new = [x for x in need if x not in rip and x not in N.FIXEDNETS and x not in order]
    if not new:
        # blocked only by nets routed earlier in this attempt: move the failing net ahead of the first of them
        idx = [order.index(x) for x in need if x in order]
        if not idx: print('STOP: blocked by protected copper', need); break
        o2 = [x for x in order if x != fnet]; o2.insert(min(idx), fnet)
        if tuple(o2) in SEEN: print('STOP: order cycle', o2); break
        order = o2; SEEN.add(tuple(order)); continue
    if len(rip) + len(new) > args.maxrip: print('STOP: rip set limit', new); break
    rip += new; order += [x for x in new if x not in order]
json.dump(HIST, open(args.out + '.json', 'w'), indent=1)
