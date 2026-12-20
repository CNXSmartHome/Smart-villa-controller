#!/usr/bin/env python3
"""seqtry.py IN OUT --rip a,b --order n1,n2,... : remove all track/via copper of the --rip nets, then close every net in
--order one link at a time with neglib.route and NO rip-up (a route touching any other-net copper is refused).
Writes OUT (+ .json) only if every net in --order ends fully connected."""
import sys, os, argparse, json, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--rip', default=''); ap.add_argument('--order', required=True)
ap.add_argument('--margins', default='4,10'); ap.add_argument('--soft', type=float, default=0.6)
args = ap.parse_args()
_argv = sys.argv[:]; sys.argv = ['neglib', 'x', 'y']
import neglib as N
sys.argv = _argv
N.a.soft = args.soft
T = open(args.inp).read()
R = set(x for x in args.rip.split(',') if x)
if R:
    b = N.load(T); T = N.apply(T, '', [], [], {x.uuid for x in b.tracks + b.vias if x.net in R}, 0, 0, 0)
LOG = []; ok = True; t0 = time.time()
for net in args.order.split(','):
    for _ in range(12):
        b = N.load(T); cs = N.comps(b, net)
        if len(cs) < 2: break
        cs.sort(key=lambda c: (len([x for x in c if x.kind == 'pad']), len(c))); A = cs[0]; B = [x for c in cs[1:] for x in c]
        r = None
        for m in [float(x) for x in args.margins.split(',')]:
            N.a.margin = m
            r = N.route(b, net, A, B, {})
            if r is not None and not r[2]: break
            if r is not None: N.LAST = 'needs rip of ' + str(sorted({x.net for x in b.tracks + b.vias if x.uuid in r[2]}))
            r = None
        if r is None:
            ok = False; LOG.append((net, 'FAIL', N.LAST)); print(net, 'FAIL', N.LAST, flush=True); break
        out, vias, rip, w, vs, vd = r
        T = N.apply(T, net, out, vias, rip, w, vs, vd)
        LOG.append((net, len(out), len(vias))); print(net, 'seg', len(out), 'via', len(vias), '%.0fs' % (time.time() - t0), flush=True)
    if not ok: break
json.dump({'ok': ok, 'log': LOG, 'rip': sorted(R), 'order': args.order}, open(args.out + '.json', 'w'), indent=1)
if ok: open(args.out, 'w').write(N.prune_dangling(T)); print('OK WROTE', args.out)
else: print('NOT OK')
