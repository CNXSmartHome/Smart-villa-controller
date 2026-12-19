#!/usr/bin/env python3
"""mono2.py IN OUT --nets a,b [--maxrip 6] [--depth 2] : transactional closure with bounded recursive repair.
For each target net: connect its components one by one (A*, F/In2/B per NEG_LAYS). A route may rip at most --maxrip
items of non-protected SELV signal nets (protected = neglib FIXEDNETS + NEG_FIXED: never touched). Every ripped net is
re-closed recursively (depth-1, same rules). The whole transaction is committed only if the board-wide open count
strictly decreases; otherwise it is discarded. Never moves footprints."""
import sys, os, argparse, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--nets', required=True)
ap.add_argument('--maxrip', type=int, default=6); ap.add_argument('--depth', type=int, default=2)
ap.add_argument('--margins', default='4,8,14'); ap.add_argument('--soft', type=float, default=2.0)
args = ap.parse_args()
_argv = sys.argv[:]; sys.argv = ['neglib', 'x', 'y']
import neglib as N
sys.argv = _argv
N.a.soft = args.soft
LOG = []
def count(T):
    b = N.load(T); op = N.opens(b); return sum(len(c) - 1 for _, c in op)
def close(T, net, depth, seen):
    for _ in range(10):
        b = N.load(T); cs = N.comps(b, net)
        if len(cs) < 2: return T
        cs.sort(key=lambda c: -len(c)); A = cs[-1]; B = [x for c in cs if c is not cs[-1] for x in c]
        best = None
        for m in [float(x) for x in args.margins.split(',')]:
            N.a.margin = m
            r = N.route(b, net, A, B, {})
            if r is None: continue
            if not r[2]: best = r; break
            if depth > 0 and len(r[2]) <= args.maxrip and (best is None or len(r[2]) < len(best[2])): best = r
        if best is None: return None
        out, vias, rip, w, vs, vd = best
        vic = sorted({x.net for x in b.tracks + b.vias if x.uuid in rip})
        if set(vic) & seen: return None
        T = N.apply(T, net, out, vias, rip, w, vs, vd)
        LOG.append((net, depth, len(out), len(vias), vic))
        for v in vic:
            T = close(T, v, depth - 1, seen | {net})
            if T is None: return None
    return None
T = open(args.inp).read(); cur = count(T); print('start opens', cur, flush=True)
for net in [n for n in args.nets.split(',') if n]:
    LOG.clear()
    T2 = close(T, net, args.depth, set())
    if T2 is None: print('fail', net, flush=True); continue
    T2 = N.prune_dangling(T2); n2 = count(T2)
    if n2 < cur:
        T, cur = T2, n2; print('COMMIT', net, '->', cur, LOG, flush=True); open(args.out, 'w').write(T)
    else: print('revert', net, n2, flush=True)
open(args.out, 'w').write(T); print('final opens', cur)
