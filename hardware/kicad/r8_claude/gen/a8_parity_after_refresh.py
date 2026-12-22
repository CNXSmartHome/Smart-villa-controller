"""Prove the field refresh changed no connectivity: compare old vs new KiCad 10 netlists (nets, nodes, comps, footprints,
values, sheet paths/tstamps) and report only field (MPN/Manufacturer/LCSC) differences. Also check the new netlist fields
equal the BOM. Usage: a8_parity_after_refresh.py <old_net.xml> <new_net.xml> <board> <bom.csv>"""
import sys, csv, xml.etree.ElementTree as ET
old, new, board, bomp = sys.argv[1:5]
def load(p):
    r = ET.parse(p).getroot()
    nets = {n.get('name'): sorted((nd.get('ref'), nd.get('pin')) for nd in n.iter('node')) for n in r.iter('net')}
    comps = {}
    for c in r.iter('comp'):
        f = {x.get('name'): (x.text or '') for x in c.iter('field')}
        tst = c.find('tstamps'); sp = c.find('sheetpath')
        comps[c.get('ref')] = dict(value=c.findtext('value'), fp=c.findtext('footprint'), tstamp=(tst.text if tst is not None else ''),
                                   sheet=(sp.get('tstamps') if sp is not None else ''), fields=f)
    return nets, comps
n0, c0 = load(old); n1, c1 = load(new)
bom = {r['Ref']: r for r in csv.DictReader(open(bomp)) if r['Board'] == board}
probs = []
if n0 != n1: probs.append(f'NETS DIFFER: {len(set(n0) ^ set(n1))} names, {sum(1 for k in n0 if k in n1 and n0[k] != n1[k])} node lists')
if set(c0) != set(c1): probs.append(f'COMPONENT SET DIFFERS: {sorted(set(c0) ^ set(c1))[:10]}')
fchg = 0
for ref in c0:
    if ref not in c1: continue
    a, b = c0[ref], c1[ref]
    for k in ('value', 'fp', 'tstamp', 'sheet'):
        if a[k] != b[k]: probs.append(f'{ref} {k}: {a[k]} -> {b[k]}')
    fa = {k: v for k, v in a['fields'].items() if k not in ('MPN', 'Manufacturer', 'LCSC')}
    fb = {k: v for k, v in b['fields'].items() if k not in ('MPN', 'Manufacturer', 'LCSC')}
    if fa != fb: probs.append(f'{ref}: other fields changed')
    fchg += any(a['fields'].get(k) != b['fields'].get(k) for k in ('MPN', 'Manufacturer', 'LCSC'))
    if ref in bom:
        for k in ('MPN', 'Manufacturer', 'LCSC'):
            if (b['fields'].get(k) or '') != bom[ref][k]: probs.append(f'{ref} {k} netlist "{b["fields"].get(k)}" != BOM "{bom[ref][k]}"')
print(f'{board}: nets {len(n1)} identical={n0 == n1}; comps {len(c1)}; refs with MPN/Mfr/LCSC change {fchg}; problems {len(probs)}')
for p in probs[:30]: print('  ', p)
sys.exit(1 if probs else 0)
