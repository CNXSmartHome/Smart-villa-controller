#!/usr/bin/env python3
"""RD-24: dedicated DRC test board for the SVC-100 custom rules (svc100_din_main_evt.kicad_dru).
Each test is a pair of copper features at a known gap: one just below the rule value (must be flagged) and one just
above (must pass). Run KiCad DRC on svc100_drc_testboard.kicad_pcb and compare with EXPECTED in drc_testboard_expected.json."""
import json,uuid,os
U=lambda:str(uuid.uuid4())
RULES=open('../svc100_din_main_evt/svc100_din_main_evt.kicad_dru').read()
tests=[]  # (id, rule, netA, netB, gap, expect_violation, layer/kind)
y=10.0
def pad(name,x,y,net,w=1.0,h=1.0,kind='smd',layers='"F.Cu" "F.Mask"',drill=None):
    if kind=='smd':
        return '\t\t(pad "%s" smd rect (at %.3f %.3f) (size %.3f %.3f) (layers %s) (net "%s") (uuid "%s"))\n'%(name,x,y,w,h,layers,net,U())
    return '\t\t(pad "%s" thru_hole circle (at %.3f %.3f) (size %.3f %.3f) (drill %.3f) (layers "*.Cu" "*.Mask") (remove_unused_layers no) (net "%s") (uuid "%s"))\n'%(name,x,y,w,h,drill,net,U())
fps=[]; zones=[]
def fp(ref,x,y,body):
    fps.append('\t(footprint "TEST:%s" (layer "F.Cu") (uuid "%s") (at %.3f %.3f)\n\t\t(property "Reference" "%s" (at 0 -2 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.1))))\n%s\t)\n'%(ref,U(),x,y,ref,U(),body))
CELL=[0]
def cell():
    i=CELL[0]; CELL[0]+=1; return 20+(i%4)*38, 20+(i//4)*28
cases=[('R',  'AC_L','GND', 8.5),('F2','AC_L','AC_N',3.2),('F1','COM','OUT1',3.0),('F2x','AC_L','COM',3.2),('Rsw','OUT2','+3V3',8.5)]
for rule,a,b,val in cases:
    for k,(gap,exp) in enumerate(((val-0.1,True),(val+0.1,False))):
        ref='T%s_%s'%(rule,'FAIL' if exp else 'PASS'); cx,cy=cell()
        fp(ref,cx,cy,pad('1',0,0,a)+pad('2',1.0+gap,0,b))
        tests.append(dict(ref=ref,rule=rule,a=a,b=b,gap=round(gap,3),expect_violation=exp))
# inner-layer test: THT AC_L pad vs GND zone on In1.Cu at a known gap (all-layer reinforced rule)
for k,(gap,exp) in enumerate(((8.4,True),(8.6,False))):
    ref='TR_INNER_%s'%('FAIL' if exp else 'PASS'); xx,yy=cell()
    fp(ref,xx,yy,pad('1',0,0,'AC_L',w=2.0,h=2.0,kind='tht',drill=1.0))
    x1=xx+1.0+gap+0.25   # In1.Cu GND track, 0.5 mm wide: copper edge at pad edge + gap
    zones.append('\t(segment (start %.3f %.3f) (end %.3f %.3f) (width 0.5) (layer "In1.Cu") (net "GND") (uuid "%s"))\n'%(x1,yy-2,x1,yy+2,U()))
    tests.append(dict(ref=ref,rule='R (inner layer In1.Cu zone)',a='AC_L',b='GND',gap=gap,expect_violation=exp))
# edge clearance
for k,(gap,exp) in enumerate(((0.9,True),(1.1,False))):
    ref='TEDGE_%s'%('FAIL' if exp else 'PASS'); fp(ref,5.0+0.5+gap,140+k*12,pad('1',0,0,'AC_N'))
    tests.append(dict(ref=ref,rule='MAINS to board edge',a='AC_N',b='Edge.Cuts',gap=gap,expect_violation=exp))
# mounting hole (NPTH 3.2) to MAINS copper
for k,(gap,exp) in enumerate(((6.3,True),(6.5,False))):
    ref='HTEST_%s'%('FAIL' if exp else 'PASS'); xx,yy=cell()
    fps.append('\t(footprint "TEST:MH" (layer "F.Cu") (uuid "%s") (at %.3f %.3f)\n\t\t(property "Reference" "%s" (at 0 -3 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.1))))\n\t\t(pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask") (uuid "%s"))\n%s\t)\n'%(U(),xx,yy,ref,U(),U(),pad('1',1.6+gap+0.5,0,'COM')))
    tests.append(dict(ref=ref,rule='MAINS to mounting hole',a='COM',b='NPTH',gap=gap,expect_violation=exp))
# default clearance sanity (SELV, 0.2 mm)
for k,(gap,exp) in enumerate(((0.15,True),(0.25,False))):
    ref='TDEF_%s'%('FAIL' if exp else 'PASS'); cx,cy=cell(); fp(ref,cx,cy,pad('1',0,0,'+3V3')+pad('2',1.0+gap,0,'GND'))
    tests.append(dict(ref=ref,rule='Default 0.2 mm',a='+3V3',b='GND',gap=gap,expect_violation=exp))
W,H=160,160
layers='''\t(layers
\t\t(0 "F.Cu" signal)
\t\t(4 "In1.Cu" signal)
\t\t(6 "In2.Cu" signal)
\t\t(2 "B.Cu" signal)
\t\t(9 "F.Adhes" user "F.Adhesive") (11 "B.Adhes" user "B.Adhesive") (13 "F.Paste" user) (15 "B.Paste" user)
\t\t(5 "F.SilkS" user "F.Silkscreen") (7 "B.SilkS" user "B.Silkscreen") (1 "F.Mask" user) (3 "B.Mask" user)
\t\t(17 "Dwgs.User" user "User.Drawings") (19 "Cmts.User" user "User.Comments") (25 "Edge.Cuts" user) (27 "Margin" user)
\t\t(31 "F.CrtYd" user "F.Courtyard") (29 "B.CrtYd" user "B.Courtyard") (35 "F.Fab" user) (33 "B.Fab" user)
\t)
'''
pcb='(kicad_pcb\n\t(version 20260206)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n\t(general (thickness 1.6) (legacy_teardrops no))\n\t(paper "A4")\n'+layers+'\t(setup (pad_to_mask_clearance 0))\n'
pcb+='\t(gr_rect (start 5 5) (end %d %d) (stroke (width 0.1) (type default)) (fill no) (layer "Edge.Cuts") (uuid "%s"))\n'%(5+W,5+H,U())
pcb+=''.join(fps)+''.join(zones)+')\n'
open('svc100_drc_testboard.kicad_pcb','w').write(pcb)
pro=json.load(open('template.kicad_pro')); pro['meta']['filename']='svc100_drc_testboard.kicad_pro'
open('svc100_drc_testboard.kicad_pro','w').write(json.dumps(pro,indent=1))
open('svc100_drc_testboard.kicad_dru','w').write(RULES)
json.dump(tests,open('drc_testboard_expected.json','w'),indent=1); print(len(tests),'tests')
