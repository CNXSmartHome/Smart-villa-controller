#!/usr/bin/env python3
"""netlist_check.py — compare the native KiCad netlist (XML, exported from the schematic with kicad-cli) with the
pad nets stored in the board. usage: python3 netlist_check.py design.net board.kicad_pcb
Reports pins missing on the board, board pads not in the netlist, and named-net mismatches
(auto-named nets 'Net-(...)' / 'unconnected-(...)' are compared by pin grouping, not by name)."""
import sys, os, collections, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbgeom
root = ET.parse(sys.argv[1]).getroot()
sch = {}
for n in root.find('nets'):
    name = n.get('name').lstrip('/')
    for nd in n.findall('node'):
        sch['%s.%s' % (nd.get('ref'), nd.get('pin'))] = name
B = pcbgeom.load(sys.argv[2])
brd = {}
for p in B.pads:
    brd.setdefault(p.label, p.net)
auto = lambda s: s.startswith('Net-(') or s.startswith('unconnected-(') or s == ''
mism = [(k, sch[k], brd[k]) for k in sch if k in brd and not auto(sch[k]) and sch[k] != brd[k]]
# grouping check for auto-named nets
g_s = collections.defaultdict(set); g_b = collections.defaultdict(set)
for k, v in sch.items():
    if k in brd and auto(v): g_s[v].add(k)
grp_bad = []
for v, pins in g_s.items():
    bn = {brd[k] for k in pins}
    if len(pins) > 1 and len(bn) != 1: grp_bad.append((v, sorted(pins), sorted(bn)))
missing = sorted(k for k in sch if k not in brd)
extra = sorted(k for k in brd if k not in sch and brd[k])
print('netlist pins %d, board pads %d' % (len(sch), len(brd)))
print('named-net mismatches %d %s' % (len(mism), mism[:20]))
print('auto-named nets split/merged on board %d %s' % (len(grp_bad), grp_bad[:10]))
print('netlist pins without a board pad %d %s' % (len(missing), missing[:20]))
print('board pads with a net but not in netlist %d %s' % (len(extra), extra[:20]))
print('RESULT: %s' % ('PASS' if not (mism or grp_bad or missing or extra) else 'REVIEW'))
