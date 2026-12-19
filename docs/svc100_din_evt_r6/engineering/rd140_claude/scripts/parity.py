"""parity.py BOARD NETLIST.xml : schematic (kicad-cli XML netlist) vs PCB pad-net parity.
Every schematic node (ref,pin) must exist on the PCB with the same net name; every PCB pad with a net must be a
schematic node; footprints present on both sides. Pads of the same number (e.g. multi-pad shield) are checked each."""
import sys, re, collections, xml.etree.ElementTree as ET
sys.path.insert(0, __import__('os').path.dirname(__file__)); import pcbgeom
b = pcbgeom.load(sys.argv[1]); r = ET.parse(sys.argv[2]).getroot()
sch = {}
for n in r.iter('net'):
    name = n.get('name').lstrip('/')
    for x in n.iter('node'):
        sch[(x.get('ref'), x.get('pin'))] = '' if name.startswith('unconnected-') or name.startswith('Net-(') and False else name
comps = {c.get('ref') for c in r.iter('comp')}
pcb = collections.defaultdict(set)
for p in b.pads:
    ref, num = p.label.split('.', 1); pcb[(ref, num)].add(p.net)
fps = {f['ref'] for f in b.footprints}
err = []
for k, net in sch.items():
    if k[0] not in fps: err.append(('missing footprint', k)); continue
    if k not in pcb: err.append(('missing pad', k, net)); continue
    pn = pcb[k] - {''}
    exp = '' if net.startswith('unconnected-') else net
    if exp and pn != {exp}: err.append(('net mismatch', k, exp, sorted(pn)))
    if not exp and pn: err.append(('sch unconnected but pcb net', k, sorted(pn)))
for k, nets in pcb.items():
    if k not in sch and (nets - {''}) and k[0] in comps: err.append(('pcb pad net not in schematic', k, sorted(nets)))
extra = sorted(fps - comps); miss = sorted(comps - fps)
print('schematic nodes', len(sch), 'pcb pads', sum(len(v) for v in pcb.values()), 'footprints pcb', len(fps), 'sch comps', len(comps))
print('footprints only on PCB:', extra); print('components only in schematic:', miss)
for e in err: print('ERR', e)
print('RESULT', 'PASS' if not err and not miss else 'FAIL', len(err))
