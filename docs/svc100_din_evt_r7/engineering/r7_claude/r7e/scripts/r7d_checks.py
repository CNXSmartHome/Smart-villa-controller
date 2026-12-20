"""R7D RD-165: independent-style checks on the board file (connectivity, parity vs fresh schematic export,
MAINS identity vs f8b7aa4, copper diff, DRC warning breakdown)."""
import sys, json, collections, re
sys.path.insert(0, 'pipe'); import pcbgeom as P
from shapely.ops import unary_union
brd, net, ref, drcj = sys.argv[1:5]
B = P.load(brd); out = {}
# 1) connectivity: pads of a net split over >1 copper island = unconnected
items, comp = P.connectivity(B)
islands = collections.defaultdict(set); padnets = collections.defaultdict(set)
for it, c in zip(items, comp):
    if it.kind == 'pad' and it.net: islands[it.net].add(c); padnets[it.net].add(it.label)
unc = {n: len(s) - 1 for n, s in islands.items() if len(s) > 1}
dangl = []
# isolated copper: track/via/fill components with no pad of the net
pad_comps = {c for it, c in zip(items, comp) if it.kind == 'pad'}
iso = collections.Counter(it.kind for it, c in zip(items, comp) if it.kind != 'pad' and it.net and c not in pad_comps)
out['connectivity'] = dict(nets_with_pads=len(islands), unconnected_links=sum(unc.values()), unconnected_nets=unc, isolated_copper_items=dict(iso))
# 2) parity vs fresh schematic netlist export (kicad-cli via MCP)
import xml.etree.ElementTree as ET
r = ET.parse(net).getroot(); sch = {}
for n in r.iter('net'):
    nm = n.get('name').lstrip('/')
    for nd in n.iter('node'): sch[(nd.get('ref'), nd.get('pin'))] = nm
pcb = {}
for p in B.pads:
    rr, pn = p.label.split('.', 1)
    if p.net: pcb[(rr, pn)] = p.net
mism = [(k, sch.get(k), pcb.get(k)) for k in set(sch) | set(pcb) if not k[0].startswith('H') and (sch.get(k) or '').split('/')[-1] != (pcb.get(k) or '').split('/')[-1] and not (sch.get(k, '').startswith('unconnected-') and k not in pcb)]
sch_refs = {k[0] for k in sch}; pcb_refs = {f['ref'] for f in B.footprints}
out['parity'] = dict(schematic_nodes=len(sch), pcb_netted_pads=len(pcb), mismatches=sorted(map(str, mism))[:50], mismatch_count=len(mism),
                     only_pcb=sorted(pcb_refs - sch_refs), only_sch=sorted(sch_refs - pcb_refs))
# 3) MAINS identity + copper diff vs reference board
MAINS = {'AC_L', 'AC_LF', 'AC_N', 'COM', 'COM_F', 'OUT1', 'OUT2', 'OUT3', 'OUT4'}
R = P.load(ref)
def cu(b, nets, L):
    return unary_union([x.geom for x in b.pads + b.tracks + b.vias if x.net in nets and L in x.layers] + [g for z in b.zones if z['net'] in nets for (LL, g) in z['fills'] if LL == L])
md = {}
for L in B.cu_layers:
    a, b = cu(R, MAINS, L), cu(B, MAINS, L); md[L] = round(a.symmetric_difference(b).area, 6)
out['mains_identity_vs_ref'] = dict(symmetric_difference_mm2=md, identical=all(v < 1e-6 for v in md.values()))
nets = sorted({x.net for x in B.pads + B.tracks + B.vias if x.net} | {x.net for x in R.pads + R.tracks + R.vias if x.net})
chg = {}
for n in nets:
    tot = 0.0
    for L in B.cu_layers:
        a = unary_union([x.geom for x in R.tracks + R.vias if x.net == n and L in x.layers]); b = unary_union([x.geom for x in B.tracks + B.vias if x.net == n and L in x.layers])
        tot += a.symmetric_difference(b).area
    if tot > 1e-6: chg[n] = round(tot, 4)
out['track_via_copper_diff_vs_ref'] = chg
fa = {f['ref']: (f['x'], f['y'], f['rot'], f['layer']) for f in R.footprints}; fb = {f['ref']: (f['x'], f['y'], f['rot'], f['layer']) for f in B.footprints}
out['placement_diff_vs_ref'] = {k: [fa.get(k), fb.get(k)] for k in set(fa) | set(fb) if fa.get(k) != fb.get(k)}
zc = {}
for z in B.zones:
    if z['keepout'] or not z['net']: continue
    for L, g in z['fills']:
        zc.setdefault((z['net'], L), 0); zc[(z['net'], L)] += g.area
zr = {}
for z in R.zones:
    if z['keepout'] or not z['net']: continue
    for L, g in z['fills']:
        zr.setdefault((z['net'], L), 0); zr[(z['net'], L)] += g.area
out['zone_fill_area_change_mm2'] = {'%s@%s' % k: round(zc.get(k, 0) - zr.get(k, 0), 3) for k in set(zc) | set(zr) if abs(zc.get(k, 0) - zr.get(k, 0)) > 1e-3}
# 4) DRC warnings by type and by footprint library
d = json.load(open(drcj)); v = d['violations']
bytype = collections.Counter(x.get('type') for x in v)
refs = collections.Counter(); libs = collections.Counter(); ex = []
fpl = {f['ref']: f['lib'] for f in B.footprints}
for x in v:
    s = json.dumps(x); m = re.findall(r'Footprint ([A-Za-z]+[0-9]+)', s) or re.findall(r'"([A-Z]+[0-9]+)"', s)
    rr = m[0] if m else '?'; refs[rr] += 1; libs[fpl.get(rr, '?').split(':')[0]] += 1
    if len(ex) < 3: ex.append(x)
out['drc_warnings'] = dict(total=len(v), by_type=dict(bytype), by_library=dict(libs), by_prefix=dict(collections.Counter(re.sub(r'\d+', '', k) for k in refs.elements())), examples=ex)
json.dump(out, open(sys.argv[5], 'w'), indent=1, default=str)
print(json.dumps({k: (val if k != 'drc_warnings' else {kk: vv for kk, vv in val.items() if kk != 'examples'}) for k, val in out.items() if k not in ('placement_diff_vs_ref',)}, indent=1, default=str)[:4000])
print('placement diffs:', len(out['placement_diff_vs_ref']))
