#!/usr/bin/env python3
"""closer.py IN OUT --nets a,b [--margin 8] [--soft 0.3] [--norip] [--maxrip 6] [--width spec]
RD-115/116 controlled closer: for each net in order, repeatedly connects the smallest copper component to the rest
of the net with neglib.route (A*, F.Cu/B.Cu only, 0.05 mm grid, hard = other-net pads + MAINS/SW/BST/GND/+3V3 copper +
MAINS_ISO + holes + edge; widths 0.8 mm for +5V/+5V_PSU/RLY_5V, 0.3 FIELD, 0.4 LAN_3V3/VBUS, else 0.2).
Inner layers are never used (In1 = GND plane, In2 = +3V3 plane). A route that would rip other-net copper is
accepted only if it rips <= --maxrip items (and never with --norip); ripped nets are logged as victims.
Writes OUT and OUT.json {closed:[...], failed:[...], victims:[...]}."""
import sys, os, json, argparse, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--nets', required=True); ap.add_argument('--margin', type=float, default=8.0)
ap.add_argument('--soft', type=float, default=0.3); ap.add_argument('--norip', action='store_true')
ap.add_argument('--maxrip', type=int, default=6); ap.add_argument('--width', default='')
ap.add_argument('--margins', default='')
args = ap.parse_args()
_argv = sys.argv[:]; sys.argv = ['neglib', 'x', 'y']
import neglib as N
sys.argv = _argv
N.a.soft = args.soft
for kv in [x for x in args.width.split(';') if x]:
    k, v = kv.split('='); N.override[k] = float(v)
T = open(args.inp).read()
log = {'closed': [], 'failed': [], 'victims': []}
margins = [float(x) for x in args.margins.split(',')] if args.margins else [args.margin, args.margin * 2]
for net in [n for n in args.nets.split(',') if n]:
    for _ in range(12):
        b = N.load(T); cs = N.comps(b, net)
        if len(cs) < 2: break
        cs.sort(key=lambda c: (len([x for x in c if x.kind == 'pad']), len(c)))
        done = False
        for A in cs[:-1]:
            Bs = [x for c in cs if c is not A for x in c]
            for m in margins:
                N.a.margin = m
                r = N.route(b, net, A, Bs, {})
                if r is None: continue
                out, vias, rip, w, vs, vd = r
                if rip and (args.norip or len(rip) > args.maxrip): continue
                vic = sorted({x.net for x in b.tracks + b.vias if x.uuid in rip})
                T = N.apply(T, net, out, vias, rip, w, vs, vd)
                lab = sorted(x.label for x in A if x.kind == 'pad')
                log['closed'].append({'net': net, 'from': lab, 'segs': len(out), 'vias': len(vias), 'w': w, 'ripped': vic})
                log['victims'] += vic
                print('closed', net, lab, 'segs', len(out), 'vias', len(vias), 'w', w, 'ripped', vic, flush=True)
                done = True; break
            if done: break
        if not done:
            log['failed'].append({'net': net, 'parts': [sorted(x.label for x in c if x.kind == 'pad') for c in cs]})
            print('FAILED', net, [sorted(x.label for x in c if x.kind == 'pad')[:4] for c in cs], flush=True)
            break
T = N.prune_dangling(T)
open(args.out, 'w').write(T)
log['victims'] = sorted(set(log['victims']))
json.dump(log, open(args.out + '.json', 'w'), indent=1)
print('victims', log['victims'])
