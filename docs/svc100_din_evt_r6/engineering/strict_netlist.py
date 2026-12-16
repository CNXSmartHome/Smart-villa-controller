#!/usr/bin/env python3
"""Bidirectional net membership comparison; duplicate physical pads collapse by pin.
Empty mechanical pads are excluded. No auto-net grouping merge is tolerated.
"""
import collections
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'hardware/kicad/svc100_din_main_evt/layout_scripts/audit'))
import pcbgeom
s = collections.defaultdict(set)
b = collections.defaultdict(set)
nc = set()
for net in ET.parse(sys.argv[1]).getroot().find('nets'):
    for pin in net.findall('node'):
        if len(net.findall('node')) == 1 and 'no_connect' in pin.get('pintype', ''):
            nc.add(pin.get('ref') + '.' + pin.get('pin'))
        s[net.get('name').lstrip('/')].add(pin.get('ref') + '.' + pin.get('pin'))
for pad in pcbgeom.load(sys.argv[2]).pads:
    if pad.net:
        b[pad.net].add(pad.label)
    elif pad.label in nc:
        b['verified-empty-NC:' + pad.label].add(pad.label)
sg = {frozenset(v) for v in s.values()}
bg = {frozenset(v) for v in b.values()}
named = {n: {'schematic': sorted(v), 'pcb': sorted(b.get(n, set()))}
         for n, v in s.items() if not n.startswith(('Net-(', 'unconnected-(')) and b.get(n) != v}
report = {'schematic_groups': len(sg), 'pcb_groups': len(bg),
          'schematic_only': sorted([sorted(v) for v in sg-bg]),
          'pcb_only': sorted([sorted(v) for v in bg-sg]), 'named_mismatches': named,
          'result': 'PASS' if sg == bg and not named else 'FAIL'}
print(json.dumps(report, indent=2))
sys.exit(0 if report['result'] == 'PASS' else 1)
