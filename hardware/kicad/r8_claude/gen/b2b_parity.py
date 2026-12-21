"""B2B 2x36 pin parity between PCB A and PCB B KiCad netlists. usage: b2b_parity.py pwr_net.xml cpu_net.xml out.md"""
import sys, xml.etree.ElementTree as ET
def pins(f):
    r = ET.parse(f).getroot(); refs = {c.get('ref') for c in r.iter('comp') if 'B2B' in (c.findtext('value') or '')}
    m = {}
    for n in r.iter('net'):
        for nd in n.iter('node'):
            if nd.get('ref') in refs: m[int(nd.get('pin'))] = n.get('name').lstrip('/')
    return sorted(refs), m
ra, a = pins(sys.argv[1]); rb, b = pins(sys.argv[2]); ok = 0; L = []
for p in range(1, 73):
    na = a.get(p, 'NC'); nb = b.get(p, 'NC')
    na = 'NC' if na.startswith('unconnected') else na; nb = 'NC' if nb.startswith('unconnected') else nb
    ok += na == nb; L.append(f'| {p} | {na} | {nb} |' + ('' if na == nb else ' **MISMATCH**'))
open(sys.argv[3], 'w').write(f'# A8 B2B pin parity — KiCad 10 netlists (PCB A {ra} / PCB B {rb})\n\n| pin | PCB A | PCB B |\n|---|---|---|\n' + '\n'.join(L) + f'\n\nResult: {ok}/72 match\n')
print(ra, rb, ok, '/72')
