"""Netlist-based electrical check for the generated R8 schematics (substitute for KiCad ERC, which
kicad-cli 7 does not provide). Compares the KiCad-exported netlist with the generator's intended
pin->net map and runs simple electrical rules.  Usage: check_netlist.py <sch> <net.xml> <report.md>"""
import sys, json, collections, xml.etree.ElementTree as ET
sch, netxml, out = sys.argv[1:4]
intended = json.load(open(sch + '.intended.json'))
root = ET.parse(netxml).getroot()
comps = {c.get('ref'): c for c in root.iter('comp')}
libparts = {}
for lp in root.iter('libpart'):
    key = (lp.get('lib'), lp.get('part'))
    libparts[key] = {p.get('num'): (p.get('name'), p.get('type')) for p in lp.iter('pin')}
actual = {}; nets = {}
for n in root.iter('net'):
    name = n.get('name'); nodes = [(nd.get('ref'), nd.get('pin'), nd.get('pintype')) for nd in n.iter('node')]
    nets[name] = nodes
    for r, p, t in nodes:
        actual[f'{r}:{p}'] = name
def norm(n):
    if n is None: return None
    return n.lstrip('/')
errs, warns, info = [], [], []
# 1 intended vs actual
flag_nets = {v for k, v in intended.items() if k.startswith('#FLG')}
for k, net in intended.items():
    if k.startswith('#'): continue
    a = actual.get(k)
    if net is None:
        if a is not None and not a.startswith('unconnected-') and not a.startswith('Net-('):
            errs.append(f'{k}: intended NC but on net {a}')
        continue
    if a is None:
        errs.append(f'{k}: intended {net} but not in netlist'); continue
    if norm(a) != net:
        errs.append(f'{k}: intended {net} but netlist {a}')
# 2 pins in netlist not intended
for k in actual:
    if k not in intended and not k.startswith('#'):
        warns.append(f'{k}: in netlist but not in generator map')
# 3 single-node nets
for name, nodes in nets.items():
    real = [x for x in nodes if not x[0].startswith('#')]
    if len(real) == 1 and not name.startswith('unconnected-'):
        r, p, t = real[0]
        if r.startswith('TP'): continue
        errs.append(f'net {name}: only one pin ({r}:{p}) - unconnected label')
# 4 power_in pins: net must contain a power_out pin, a PWR_FLAG, or a regulator output
pwr_ok_nets = set()
for name, nodes in nets.items():
    if any(t in ('power_out',) for r, p, t in nodes) or name.lstrip('/') in flag_nets:
        pwr_ok_nets.add(name)
for name, nodes in nets.items():
    pins_in = [f'{r}:{p}' for r, p, t in nodes if t == 'power_in']
    if pins_in and name not in pwr_ok_nets:
        warns.append(f'net {name}: power_in pins {pins_in[:4]}{"..." if len(pins_in) > 4 else ""} without power_out/PWR_FLAG (KiCad ERC would flag)')
# 5 output-output conflicts
for name, nodes in nets.items():
    outs = [f'{r}:{p}' for r, p, t in nodes if t in ('output', 'power_out')]
    if len({o.split(':')[0] for o in outs}) > 1:
        errs.append(f'net {name}: multiple push-pull outputs {outs}')
# 6 input-only nets (no driver, no passive)
for name, nodes in nets.items():
    types = [t for r, p, t in nodes]
    if types and all(t == 'input' for t in types):
        errs.append(f'net {name}: only inputs, no driver {[(r,p) for r,p,t in nodes]}')
# 7 duplicate references with different values
vals = collections.defaultdict(set)
for r, c in comps.items(): vals[r].add(c.findtext('value'))
for r, v in vals.items():
    if len(v) > 1: warns.append(f'{r}: units carry different values {v}')
with open(out, 'w') as f:
    f.write(f'# Netlist check — {sch.split("/")[-1]}\n\n')
    f.write('Tool: `kicad-cli 7.0.11 sch export netlist` + `check_netlist.py` (KiCad 7 CLI has no ERC; run KiCad 8/9 ERC on the Mac before schematic sign-off).\n\n')
    f.write(f'- Components: {len(comps)}\n- Nets: {len(nets)}\n- Intended pin assignments: {len(intended)}\n- **Errors: {len(errs)}**\n- Warnings: {len(warns)}\n\n')
    f.write('## Errors\n' + ('\n'.join('- ' + e for e in errs) or '- none') + '\n\n## Warnings\n' + ('\n'.join('- ' + w for w in warns) or '- none') + '\n')
print(len(comps), 'comps', len(nets), 'nets', len(errs), 'errors', len(warns), 'warnings')
for e in errs[:40]: print('E', e)
for w in warns[:20]: print('W', w)
