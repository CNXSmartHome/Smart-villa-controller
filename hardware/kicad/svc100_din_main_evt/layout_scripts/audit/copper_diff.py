#!/usr/bin/env python3
"""copper_diff.py (RD-77) — before/after copper geometry diff between two .kicad_pcb files.
usage: python3 copper_diff.py BEFORE.kicad_pcb AFTER.kicad_pcb [--allow NET ...] [--dru-before F --dru-after F]
       [--pro-before F --pro-after F] [--json out.json]
Compares, by geometry (not uuid):
  tracks/arcs  : (layer, net, start, end, width) [arcs add mid]
  vias         : (net, x, y, size, drill, layer span)
  footprints   : ref -> (lib id, x, y, rotation, side) and each pad's net
  zones        : uuid -> (name, net, layers, outline, every setting line except fills)   [fills are ignored]
  rules        : .kicad_dru text and the net-class / rules sections of .kicad_pro (when given)
Every changed net not in --allow is reported as UNAUTHORIZED, and the exit code is 2. Nothing is changed.
Requires pcbgeom.py next to this file (stdlib + shapely only).
"""
import sys, os, re, json, argparse, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom

ap = argparse.ArgumentParser()
ap.add_argument('before'); ap.add_argument('after')
ap.add_argument('--allow', nargs='*', default=[])
ap.add_argument('--dru-before'); ap.add_argument('--dru-after')
ap.add_argument('--pro-before'); ap.add_argument('--pro-after')
ap.add_argument('--json')
a = ap.parse_args()

r3 = lambda v: round(float(v), 4)

def copper(B):
    T = collections.Counter(); V = collections.Counter()
    for it in B.tracks:
        s = it.raw
        pts = tuple((r3(x), r3(y)) for x, y in re.findall(r'\((?:start|mid|end) ([-\d.]+) ([-\d.]+)\)', s))
        if it.kind == 'track':
            pts = tuple(sorted(pts))
        T[(it.kind, it.layers[0], it.net, pts, r3(re.search(r'\(width ([-\d.]+)\)', s).group(1)))] += 1
    for it in B.vias:
        s = it.raw
        x, y = re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', s).groups()
        V[(it.net, r3(x), r3(y), r3(re.search(r'\(size ([-\d.]+)\)', s).group(1)),
           r3(re.search(r'\(drill ([-\d.]+)\)', s).group(1)), it.layers[0], it.layers[-1])] += 1
    return T, V

def fps(B):
    out = {}
    for f in B.footprints:
        out[f['ref']] = (f['lib'], r3(f['x']), r3(f['y']), r3(f['rot']), f['layer'])
    padnet = {p.label: p.net for p in B.pads}
    return out, padnet

def zones(B):
    out = {}
    for z in B.zones:
        body = re.sub(r'\(filled_polygon[\s\S]*?\n\t\t\)', '', z['raw'])
        body = re.sub(r'\s+', ' ', body)
        out[z['uuid']] = dict(name=z['name'], net=z['net'], layers=z['layers'],
                              digest=hashlib.sha1(body.encode()).hexdigest()[:12],
                              outline_pts=len(z['outline']))
    return out

b, c = pcbgeom.load(a.before), pcbgeom.load(a.after)
Tb, Vb = copper(b); Tc, Vc = copper(c)
rep = collections.OrderedDict()
tr_rm = Tb - Tc; tr_add = Tc - Tb; v_rm = Vb - Vc; v_add = Vc - Vb
nets = collections.defaultdict(lambda: dict(tracks_added=0, tracks_removed=0, vias_added=0, vias_removed=0))
for k, n in tr_add.items(): nets[k[2]]['tracks_added'] += n
for k, n in tr_rm.items(): nets[k[2]]['tracks_removed'] += n
for k, n in v_add.items(): nets[k[0]]['vias_added'] += n
for k, n in v_rm.items(): nets[k[0]]['vias_removed'] += n
rep['nets_changed'] = dict(sorted(nets.items()))
unauth = sorted(n for n in nets if n not in a.allow)
rep['unauthorized_nets'] = unauth
rep['removed_tracks'] = [list(k) for k in tr_rm]
rep['removed_vias'] = [list(k) for k in v_rm]
Fb, Pb = fps(b); Fc, Pc = fps(c)
rep['footprints_changed'] = {r: dict(before=Fb.get(r), after=Fc.get(r)) for r in sorted(set(Fb) | set(Fc)) if Fb.get(r) != Fc.get(r)}
rep['pad_net_changes'] = {p: [Pb.get(p), Pc.get(p)] for p in sorted(set(Pb) | set(Pc)) if Pb.get(p) != Pc.get(p)}
Zb, Zc = zones(b), zones(c)
rep['zones_changed'] = {u: dict(before=Zb.get(u), after=Zc.get(u)) for u in sorted(set(Zb) | set(Zc)) if Zb.get(u) != Zc.get(u)}
def h(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest() if p else None
if a.dru_before and a.dru_after:
    rep['dru'] = dict(before=h(a.dru_before), after=h(a.dru_after), identical=h(a.dru_before) == h(a.dru_after))
if a.pro_before and a.pro_after:
    def rules(p):
        j = json.load(open(p))
        sel = {k: j.get('board', {}).get('design_settings', {}).get(k) for k in ('rules', 'track_widths', 'via_dimensions')}
        sel['net_settings'] = j.get('net_settings', {}).get('classes')
        sel['netclass_patterns'] = j.get('net_settings', {}).get('netclass_patterns')
        return sel
    rb, rc = rules(a.pro_before), rules(a.pro_after)
    rep['pro_rules'] = dict(identical=rb == rc, changed_keys=[k for k in rb if rb[k] != rc[k]])

print('copper_diff: %s -> %s' % (os.path.basename(a.before), os.path.basename(a.after)))
print(' tracks +%d -%d, vias +%d -%d' % (sum(tr_add.values()), sum(tr_rm.values()), sum(v_add.values()), sum(v_rm.values())))
for n, d in rep['nets_changed'].items():
    print('  %-14s %s %s' % (n, d, '' if n in a.allow else '<-- UNAUTHORIZED'))
print(' footprints changed: %s' % (', '.join('%s %s->%s' % (r, v['before'][1:4] if v['before'] else None, v['after'][1:4] if v['after'] else None)
                                             for r, v in rep['footprints_changed'].items()) or 'none'))
print(' pad net changes: %s' % (rep['pad_net_changes'] or 'none'))
print(' zones changed (fills ignored): %s' % (list(rep['zones_changed']) or 'none'))
if 'dru' in rep: print(' .kicad_dru identical: %s' % rep['dru']['identical'])
if 'pro_rules' in rep: print(' .kicad_pro rules/netclasses identical: %s %s' % (rep['pro_rules']['identical'], rep['pro_rules']['changed_keys']))
print(' RESULT: %s' % ('PASS (only authorized nets changed)' if not unauth and not rep['zones_changed'] and not rep['pad_net_changes']
                       else 'REVIEW (unauthorized nets / zones / pad nets changed)'))
if a.json:
    json.dump(rep, open(a.json, 'w'), indent=1, default=str)
sys.exit(2 if unauth else 0)
