#!/usr/bin/env python3
"""monotone.py IN OUT [--maxrip 3] [--soft 2] [--rounds 3] [--width ...]
Transactional completion: for each open link (P0 first) try a route that rips at most --maxrip SELV items, then immediately
re-route every link that the rip opened. Commit only if the board-wide open count strictly decreases and no hard
obstacle is violated; otherwise revert. Never removes MAINS/SW/BST/GND/+3V3 copper or pads; never moves footprints."""
import sys, os, argparse, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import neglib as N
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--maxrip', type=int, default=3); ap.add_argument('--soft', type=float, default=2.0)
ap.add_argument('--margin', type=float, default=4.0); ap.add_argument('--rounds', type=int, default=3)
ap.add_argument('--width', default='')
a = ap.parse_args()
N.a.soft = a.soft; N.a.margin = a.margin
for kv in [x for x in a.width.split(';') if x]:
    k, v = kv.split('='); N.override[k] = float(v)
T = N.rip_violators(open(a.inp).read())
def count(T):
    b = N.load(T); op = N.opens(b); return sum(len(c) - 1 for _, c in op), op, b
PRI = ['+5V', '+5V_PSU', 'RLY_5V', 'PSU_SENSE', 'PSU_OK', 'RLY_INH_A', 'RLY_INH', 'ARM_Q', 'GATE3', 'COIL3']
log = []
cur, op, b = count(T); print('start opens', cur, flush=True)
for rnd in range(a.rounds):
    improved = False
    keys = sorted({n for n, _ in op}, key=lambda n: (PRI.index(n) if n in PRI else 99, n))
    for net in keys:
        b = N.load(T); cs = N.comps(b, net)
        if len(cs) < 2: continue
        cs.sort(key=lambda c: -len(c))
        for k in range(1, len(cs)):
            b = N.load(T); cs = N.comps(b, net)
            if len(cs) < 2: break
            cs.sort(key=lambda c: -len(c)); A = cs[-1]; B = [x for c in cs if c is not cs[-1] for x in c]
            r = N.route(b, net, A, B, {})
            if r is None: log.append((net, 'noroute')); continue
            out, vias, rip, w, vs, vd = r
            if len(rip) > a.maxrip: log.append((net, 'rip>%d' % a.maxrip, len(rip))); continue
            ripped_nets = sorted({x.net for x in b.tracks + b.vias if x.uuid in rip})
            T2 = N.apply(T, net, out, vias, rip, w, vs, vd)
            ok = True
            for rn in ripped_nets:          # one level of repair, rip budget 0
                for _ in range(4):
                    b2 = N.load(T2); cs2 = N.comps(b2, rn)
                    if len(cs2) < 2: break
                    cs2.sort(key=lambda c: -len(c)); A2 = cs2[-1]; B2 = [x for c in cs2 if c is not cs2[-1] for x in c]
                    r2 = N.route(b2, rn, A2, B2, {})
                    if r2 is None or r2[2]: ok = False; break
                    T2 = N.apply(T2, rn, *r2[:2], set(), *r2[3:])
                if not ok: break
            n2, op2, _ = count(T2)
            if n2 < cur:
                T, cur, op = T2, n2, op2; improved = True
                log.append((net, 'COMMIT', cur, ripped_nets)); print('commit', net, '->', cur, ripped_nets, flush=True)
                open(a.out, 'w').write(T)
            else:
                log.append((net, 'revert', n2)); print('revert', net, n2, flush=True)
    if not improved: break
T = N.prune_dangling(T); open(a.out, 'w').write(T)
json.dump(log, open(a.out + '.log.json', 'w'), indent=0)
n, op, _ = count(T); print('final opens', n, sorted({x for x, _ in op}), flush=True)
