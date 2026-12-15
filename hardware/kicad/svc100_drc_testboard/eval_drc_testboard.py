#!/usr/bin/env python3
"""Compare KiCad DRC output of the test board with drc_testboard_expected.json; writes drc_testboard_result.md"""
import json,re,math
pcb=open('svc100_drc_testboard.kicad_pcb').read()
pos={m.group(3):(float(m.group(1)),float(m.group(2))) for m in re.finditer(r'\(footprint "TEST:\w+" \(layer "F.Cu"\) \(uuid "[^"]+"\) \(at ([\d.]+) ([\d.]+)\)\n\t\t\(property "Reference" "([^"]+)"',pcb)}
exp=json.load(open('drc_testboard_expected.json')); vio=[x for x in (lambda d:d['violations'] if isinstance(d,dict) else d)(json.load(open('svc100_drc_testboard_drc_violations.json'))) if x['type'] not in ('lib_footprint_issues','track_dangling')]
hit={t['ref']:[] for t in exp}
for v in vio:
    x,y=v['location']['x'],v['location']['y']
    if v['type']=='copper_edge_clearance':   # KiCad reports the location at the outline corner: match by the measured value
        a=float(re.search(r'actual ([\d.]+) mm',v['message']).group(1)); r=[t['ref'] for t in exp if t['b']=='Edge.Cuts' and abs(t['gap']-a)<0.01]
        if r: hit[r[0]].append('%s: %s'%(v['type'],v['message'])); continue
    ref=min(pos,key=lambda r:math.hypot(pos[r][0]-x,pos[r][1]-y)+ (0 if abs(pos[r][1]-y)<1 else 50))
    hit[ref].append('%s: %s'%(v['type'],v['message']))
rows=[]; ok=True
for t in exp:
    got=bool(hit[t['ref']]); good=got==t['expect_violation']; ok&=good
    rows.append('| %s | %s | %s-%s | %.2f | %s | %s | %s | %s |'%(t['ref'],t['rule'],t['a'],t['b'],t['gap'],'flag' if t['expect_violation'] else 'pass','flagged' if got else 'clean','OK' if good else '**MISMATCH**','<br>'.join(hit[t['ref']])[:200]))
out='# DRC test board result (KiCad 10.0.4 DRC, rules svc100_din_main_evt.kicad_dru)\n\n| Test | Rule | Nets | Gap mm | Expected | KiCad | Result | KiCad message |\n|---|---|---|---|---|---|---|---|\n'+'\n'.join(rows)
out+='\n\nOverall: **%s** (%d tests). lib_footprint_issues (TEST footprints are not in a library) and track_dangling (inner-layer test tracks are intentionally unconnected) warnings ignored. Edge violations are matched by measured value because KiCad reports them at the outline corner.\n'%('ALL TESTS MATCH' if ok else 'MISMATCH - see table',len(exp))
open('drc_testboard_result.md','w').write(out); print(out)
