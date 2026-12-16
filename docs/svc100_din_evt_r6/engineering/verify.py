#!/usr/bin/env python3
"""Capture reproducible, read-only audit evidence. Run with Python + Shapely.
Native DRC must be run separately on a refilled board; these are supplemental.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
PCB = ROOT / 'hardware/kicad/svc100_din_main_evt'
SCRIPTS = PCB / 'layout_scripts'
ap = argparse.ArgumentParser()
ap.add_argument('checkpoint')
args = ap.parse_args()
out = Path(__file__).resolve().parent / args.checkpoint
out.mkdir(parents=True, exist_ok=True)
board = PCB / 'svc100_din_main_evt.kicad_pcb'
for name, commit in [('R3', 'e376d57'), ('M45', '584c84d00f0dfcb4318f5f8b2dd5ce528b63cb0f')]:
    dest = out / (name + '.kicad_pcb')
    dest.write_bytes(subprocess.check_output(['git', 'show', commit + ':' + str(board.relative_to(ROOT))], cwd=ROOT))
checks = {
    'connectivity': [SCRIPTS / 'conn_check.py', board],
    'mains-identity-R3': [SCRIPTS / 'mains_identity.py', out / 'R3.kicad_pcb', board],
    'plane-audit': [SCRIPTS / 'audit/plane_audit.py', board],
    'netlist-check': [SCRIPTS / 'audit/netlist_check.py', PCB / 'svc100_din_main_evt.net', board],
    'copper-diff-M45': [SCRIPTS / 'audit/copper_diff.py', out / 'M45.kicad_pcb', board],
}
for name, command in checks.items():
    result = subprocess.run([sys.executable] + list(map(str, command)), capture_output=True, text=True)
    (out / (name + '.txt')).write_text(result.stdout + result.stderr)
    print(name, 'exit', result.returncode, result.stdout[-180:].strip())
manifest = {'commit': subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip(),
            'board_sha256': hashlib.sha256(board.read_bytes()).hexdigest()}
drc = out / 'native-drc.json'
if drc.exists():
    d = json.loads(drc.read_text())
    manifest['native_drc'] = dict(collections.Counter(v['severity'] + ':' + v['type'] for v in d['violations']))
    manifest['native_missing_connections'] = len(d['unconnected_items'])
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(manifest, indent=2))
