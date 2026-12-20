"""R7C C7: THT pads with solid zone connection (zone_connect 2) -> layers, connected plane area, hole, pad, neighbours."""
import re, sys, json, math
sys.path.insert(0, 'pipe'); import pcbgeom as P
path = sys.argv[1]; B = P.load(path); t = B.text
rows = []
for s, e, fp in P.blocks(t, 'footprint'):
    ref = re.search(r'\(property "Reference" "([^"]+)"', fp).group(1)
    val = re.search(r'\(property "Value" "([^"]*)"', fp).group(1)
    lib = re.match(r'\(footprint "([^"]*)"', fp).group(1)
    pads = list(P.blocks(fp, 'pad'))
    first_pad = fp.find('(pad ')
    fp_zc = re.search(r'\(zone_connect (\d)\)', fp[:first_pad] if first_pad > 0 else fp)
    for _, _, pd in pads:
        m = re.match(r'\(pad "([^"]*)" (\w+) (\w+)', pd); num, kind, shape = m.groups()
        zc = re.search(r'\(zone_connect (\d)\)', pd)
        mode = int(zc.group(1)) if zc else (int(fp_zc.group(1)) if fp_zc else None)
        if mode != 2: continue
        net = P._net(pd)
        dr = re.search(r'\(drill (?:oval )?([\d.]+)', pd); sz = re.search(r'\(size ([\d.]+) ([\d.]+)\)', pd)
        rows.append(dict(ref=ref, value=val, lib=lib, pad=num, kind=kind, net=net, drill=float(dr.group(1)) if dr else None,
                         pad_size=[float(sz.group(1)), float(sz.group(2))], level='pad' if zc else 'footprint'))
# which zone fills each solid pad actually touches (same net), per layer, and the plane area on that layer
padgeo = {p.label: p for p in B.pads}
for r in rows:
    g = padgeo.get('%s.%s' % (r['ref'], r['pad']))
    r['zones'] = []
    if g is None: continue
    for z in B.zones:
        if z['keepout'] or z['net'] != r['net']: continue
        for L, f in z['fills']:
            if L in g.layers and f.buffer(0.01).intersects(g.geom):
                r['zones'].append(dict(zone=z['name'], layer=L, plane_area_mm2=round(f.area, 1)))
    c = g.geom.centroid; r['xy'] = [round(c.x, 2), round(c.y, 2)]
json.dump(rows, open(sys.argv[2], 'w'), indent=1)
for r in rows:
    print('%-5s %-4s %-4s %-9s %-8s drill %-4s pad %-11s planes %s' % (r['ref'], r['pad'], r['kind'][:3], r['net'], r['level'], r['drill'], r['pad_size'],
          ', '.join('%s %.0f' % (z['layer'], z['plane_area_mm2']) for z in r['zones']) or 'none'))
