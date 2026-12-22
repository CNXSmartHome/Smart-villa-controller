"""PCB <-> KiCad netlist pad-net parity. usage: a8_pcb_net_parity.py board.kicad_pcb netlist.xml"""
import re, sys, collections, xml.etree.ElementTree as ET
pcb, net = sys.argv[1:3]
want = {}
for n in ET.parse(net).getroot().iter('net'):
    for nd in n.iter('node'): want[(nd.get('ref'), nd.get('pin'))] = n.get('name').lstrip('/')
t = open(pcb).read(); have = {}
for m in re.finditer(r'\n\t\(footprint "', t):
    s = m.start(); e = t.find('\n\t(footprint "', s + 5); e = len(t) if e < 0 else e; blk = t[s:e]
    ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
    for pm in re.finditer(r'\(pad "([^"]*)" (?:(?!\n\t\t\(pad ).)*', blk, re.S):
        nn = re.search(r'\(net "([^"]*)"\)', pm.group(0))
        if pm.group(1): have.setdefault((ref, pm.group(1)), set()).add(nn.group(1) if nn else None)
bad = [(k, v, have.get(k)) for k, v in want.items() if have.get(k) != {v}]
miss_fp = sorted({k[0] for k in want} - {k[0] for k in have})
print(f'{pcb}: netlist pads {len(want)}, mismatches {len(bad)}, footprints missing {len(miss_fp)}', bad[:5], miss_fp[:5])
sys.exit(1 if bad or miss_fp else 0)
