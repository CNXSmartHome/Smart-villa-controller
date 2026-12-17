#!/usr/bin/env python3
"""Supplement native DRC with exact diff, isolation and per-net regression evidence.
Run with the isolated Shapely environment, after native refill/save/DRC.
"""
import collections
import json
from pathlib import Path
import re
import subprocess
import sys
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
ENG = Path(__file__).resolve().parent
AUDIT = ROOT / 'hardware/kicad/svc100_din_main_evt/layout_scripts/audit'
sys.path.insert(0, str(AUDIT))
import pcbgeom

before, after, drc, output = map(Path, sys.argv[1:5])
output.mkdir(parents=True, exist_ok=True)
allowed = ['DI1', 'DI1_A', 'DI1_C', 'DI1_S', 'DI1_T', 'GND']
commands = {
    'copper-diff': [sys.executable, AUDIT/'copper_diff.py', before, after, '--allow', *allowed, '--json', output/'copper-diff.json'],
    'strict-netlist': [sys.executable, ENG/'strict_netlist.py', ENG/'rd90/fresh.net', after],
    'planes': [sys.executable, AUDIT/'plane_audit.py', after],
    'native-identity': ['/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3', ENG/'native_identity.py', ENG/'baseline/R3.kicad_pcb', after],
}
for name, command in commands.items():
    r = subprocess.run(list(map(str, command)), capture_output=True, text=True)
    (output/(name+'.txt')).write_text(r.stdout+r.stderr)
    assert r.returncode == 0, name
a, b = pcbgeom.load(before), pcbgeom.load(after)
old = {i.uuid for i in a.tracks+a.vias}
new = [i for i in b.tracks+b.vias if i.uuid not in old]
iso_a = [z for z in a.zones if z['name']=='MAINS_ISO']
iso_b = [z for z in b.zones if z['name']=='MAINS_ISO']
assert [(z['outline'],z['layers']) for z in iso_a] == [(z['outline'],z['layers']) for z in iso_b]
iso = unary_union([Polygon(z['outline']) for z in iso_b])
mains = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}
mc = unary_union([i.geom for i in b.pads+b.tracks+b.vias if i.net in mains])
report = {'new_objects': len(new), 'MAINS_ISO_unchanged': True,
          'new_copper_inside_MAINS_ISO': [i.uuid for i in new if i.geom.intersection(iso).area>1e-8],
          'minimum_new_copper_to_mains_mm': min(i.geom.distance(mc) for i in new),
          'added_copper_bounds_mm': unary_union([i.geom for i in new]).bounds}
assert not report['new_copper_inside_MAINS_ISO'] and report['minimum_new_copper_to_mains_mm']>=8.5
(output/'insulation.json').write_text(json.dumps(report,indent=2))
base = json.loads((ENG/'baseline/native-drc.json').read_text())
candidate = json.loads(drc.read_text())
def counts(d):
    return collections.Counter(re.search(r'\[([^]]+)\]',x['items'][0]['description']).group(1) for x in d['unconnected_items'])
ca, cb = counts(base), counts(candidate)
regressions = {n:[ca[n],cb[n]] for n in cb if cb[n]>ca[n]}
summary = {'baseline_missing':sum(ca.values()),'candidate_missing':sum(cb.values()),
           'per_net_regressions':regressions,'completed_nets':[n for n in ca if n not in cb],
           'violations':dict(collections.Counter(v['severity']+':'+v['type'] for v in candidate['violations']))}
assert not regressions
(output/'connectivity.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
