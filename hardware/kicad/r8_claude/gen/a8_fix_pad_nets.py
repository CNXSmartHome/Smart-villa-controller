"""Re-assign every pad net in a .kicad_pcb from the KiCad netlist (used after the MCP sync attached PCB A net names to PCB B).
usage: a8_fix_pad_nets.py board.kicad_pcb netlist.xml"""
import re, sys, xml.etree.ElementTree as ET
pcb, net = sys.argv[1:3]
want = {}
for n in ET.parse(net).getroot().iter('net'):
    name = n.get('name').lstrip('/')
    for nd in n.iter('node'): want[(nd.get('ref'), nd.get('pin'))] = name
t = open(pcb).read(); out = []; last = 0; changed = 0; missing = 0
for m in re.finditer(r'\n\t\(footprint "', t):
    s = m.start() + 2; d = 0; j = s
    while True:
        c = t[j]
        if c == '(': d += 1
        elif c == ')':
            d -= 1
            if d == 0: break
        elif c == '"':
            j += 1
            while t[j] != '"': j += 2 if t[j] == '\\' else 1
        j += 1
    b = t[s:j + 1]; ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1)
    def fix(pm):
        global changed, missing
        pad = pm.group(0); num = re.match(r'\(pad "([^"]*)"', pad).group(1); nm = want.get((ref, num))
        if nm is None:
            missing += 1; return re.sub(r'\n\t+\(net "[^"]*"\)', '', pad)
        new = re.sub(r'\(net "[^"]*"\)', f'(net "{nm}")', pad) if '(net "' in pad else pad.replace('\n\t\t\t(uuid', f'\n\t\t\t(net "{nm}")\n\t\t\t(uuid', 1)
        changed += new != pad; return new
    b2 = re.sub(r'\(pad "[^"]*" (?:(?!\n\t\t\(pad ).)*', fix, b, flags=re.S)
    out.append(t[last:s]); out.append(b2); last = j + 1
out.append(t[last:]); open(pcb, 'w').write(''.join(out))
print('pads changed', changed, 'pads without netlist entry (mechanical/unnamed)', missing)
