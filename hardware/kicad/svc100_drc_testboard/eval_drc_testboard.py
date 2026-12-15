#!/usr/bin/env python3
"""Compare KiCad DRC output of the test board with drc_testboard_expected.json; writes drc_testboard_result.md.
A FAIL case only counts as matched if a violation is reported in its cell AND the message names the expected rule."""
import json,re,math,os,collections
HERE=os.path.dirname(os.path.abspath(__file__))
exp=json.load(open(os.path.join(HERE,'drc_testboard_expected.json')))
d=json.load(open(os.path.join(HERE,'svc100_drc_testboard_drc_violations.json'))); d=d['violations'] if isinstance(d,dict) else d
IGN=('lib_footprint_issues','track_dangling','duplicate_footprints','lib_footprint_mismatch','isolated_copper','courtyards_overlap','silk_overlap','silk_over_copper')
vio=[v for v in d if v['type'] not in IGN]
hit=collections.defaultdict(list)
for v in vio:
    x,y=v['location']['x'],v['location']['y']
    if v['type']=='copper_edge_clearance':
        a=float(re.search(r'actual ([\d.]+) mm',v['message']).group(1)); r=[t['ref'] for t in exp if t['b']=='Edge.Cuts' and abs(t['gap']-a)<0.01]
        if r: hit[r[0]].append('%s: %s'%(v['type'],v['message'])); continue
    t=min((t for t in exp if t['x'] is not None),key=lambda t:math.hypot(t['x']-x,t['y']-y)); hit[t['ref']].append('%s: %s'%(v['type'],v['message']))
rows=[]; ok=True
for t in exp:
    msgs=hit.get(t['ref'],[]); got=bool(msgs)
    named=(not t['expect_violation']) or any(t['expect_rule'].lower() in m.lower() for m in msgs)
    good=(got==t['expect_violation']) and named; ok&=good
    rows.append('| %s | %s | %s / %s | %.2f | %s | %s | %s | %s |'%(t['ref'],t['rule'],t['a'],t['b'],t['gap'],('flag by "%s"'%t['expect_rule']) if t['expect_violation'] else 'clean','flagged' if got else 'clean','OK' if good else '**MISMATCH**','<br>'.join(m[:150] for m in msgs[:3])))
out='# DRC test board result (KiCad 10.0.4 DRC, rules svc100_din_main_evt.kicad_dru, EVT-R2 / RD-27)\n\n| Test | Case | A / B | Gap mm | Expected | KiCad | Result | KiCad messages (first 3) |\n|---|---|---|---|---|---|---|---|\n'+'\n'.join(rows)
out+='\n\nOverall: **%s** (%d cases). A FAIL case only matches when the message names the intended rule (positive control per rule). Ignored warning types: %s. Edge violations are matched by measured value (KiCad reports them at the outline corner).\n'%('ALL CASES MATCH' if ok else 'MISMATCH - see table',len(exp),', '.join(IGN))
open(os.path.join(HERE,'drc_testboard_result.md'),'w').write(out); print(out)
