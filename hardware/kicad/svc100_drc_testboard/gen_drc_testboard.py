#!/usr/bin/env python3
"""RD-24 / RD-27: dedicated DRC test board for the SVC-100 custom rules (../svc100_din_main_evt/svc100_din_main_evt.kicad_dru).
Each case is a pair of features at a known edge-to-edge gap: just below the rule value (must be flagged, by the named rule) and
just above (must be clean). Every rule therefore has a positive control: a rule that KiCad silently ignores (e.g. because of an
unsupported condition term) shows up as a MISMATCH. Run DRC on svc100_drc_testboard.kicad_pcb, then eval_drc_testboard.py."""
import json,uuid,os
U=lambda:str(uuid.uuid4())
HERE=os.path.dirname(os.path.abspath(__file__))
RULES=open(os.path.join(HERE,'..','svc100_din_main_evt','svc100_din_main_evt.kicad_dru')).read()
tests=[]
def pad(name,x,y,net,w=1.0,h=1.0,kind='smd',layers='"F.Cu" "F.Mask"',drill=None):
    if kind=='smd':
        return '\t\t(pad "%s" smd rect (at %.3f %.3f) (size %.3f %.3f) (layers %s) (net "%s") (uuid "%s"))\n'%(name,x,y,w,h,layers,net,U())
    return '\t\t(pad "%s" thru_hole circle (at %.3f %.3f) (size %.3f %.3f) (drill %.3f) (layers "*.Cu" "*.Mask") (remove_unused_layers no) (net "%s") (uuid "%s"))\n'%(name,x,y,w,h,drill,net,U())
fps=[]; extra=[]
def fp(ref,x,y,body):
    fps.append('\t(footprint "TEST:%s" (layer "F.Cu") (uuid "%s") (at %.3f %.3f)\n\t\t(property "Reference" "%s" (at 0 -2 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.1))))\n%s\t)\n'%(ref,U(),x,y,ref,U(),body))
CELL=[0]
def cell():
    i=CELL[0]; CELL[0]+=1; return 20+(i%5)*38, 20+(i//5)*26
def T(ref,rule,a,b,gap,exp,expect_rule='',x=None,y=None):
    tests.append(dict(ref=ref,rule=rule,a=a,b=b,gap=round(gap,3),expect_violation=exp,expect_rule=expect_rule,x=x,y=y))
def pair(tag,val,f,rule,a,b,er):
    for gap,exp in ((val-0.1,True),(val+0.1,False)):
        ref='%s_%s'%(tag,'FAIL' if exp else 'PASS'); cx,cy=cell(); f(ref,cx,cy,gap); T(ref,rule,a,b,gap,exp,er if exp else '',cx+5,cy)
def zone(net,layer,x0,y0,x1,y1,name=''):
    pts='(xy %.3f %.3f) (xy %.3f %.3f) (xy %.3f %.3f) (xy %.3f %.3f)'%(x0,y0,x1,y0,x1,y1,x0,y1)
    extra.append('\t(zone (net "%s") (layer "%s") (uuid "%s")%s (hatch edge 0.5) (connect_pads (clearance 0.2)) (min_thickness 0.25) (filled_areas_thickness no) (fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5) (island_removal_mode 1)) (polygon (pts %s)) (filled_polygon (layer "%s") (pts %s)))\n'%(net,layer,U(),' (name "%s")'%name if name else '',pts,layer,pts))
# 1 basic rule pairs (pad edge to pad edge, 1 x 1 mm pads)
basic=[('TR','R','AC_L','GND',8.5,'R clearance'),('TF2','F2','AC_L','AC_N',3.2,'F2'),('TF1','F1','COM','OUT1',3.0,'F1'),('TF2x','F2x','AC_L','COM',3.2,'F2'),('TRsw','Rsw','OUT2','+3V3',8.5,'R clearance')]
for tag,rule,a,b,val,er in basic:
    pair(tag,val,lambda ref,cx,cy,gap,a=a,b=b:fp(ref,cx,cy,pad('1',0,0,a)+pad('2',1.0+gap,0,b)),rule,a,b,er)
# 2 creepage positive control: same geometry, rule named in the message must be the creepage rule
pair('TCREEP',8.5,lambda ref,cx,cy,gap:fp(ref,cx,cy,pad('1',0,0,'AC_N')+pad('2',1.0+gap,0,'+5V')),'R creepage (netted SELV)','AC_N','+5V','R creepage')
# 3 reversed A/B ordering: SELV footprint written first, MAINS footprint second (separate footprints)
def rev(ref,cx,cy,gap):
    fp(ref,cx+1.0+gap,cy,pad('1',0,0,'GND')); fp(ref+'_M',cx,cy,pad('1',0,0,'AC_L'))
pair('TREV',8.5,rev,'R, reversed item order','GND (first)','AC_L','R clearance')
# 4 floating conductive pad (no net) near MAINS
pair('TFLOAT',8.5,lambda ref,cx,cy,gap:fp(ref,cx,cy,pad('1',0,0,'COM')+pad('2',1.0+gap,0,'')),'R, floating pad (no net)','COM','<no net>','R clearance')
# 5 isolated copper island: no-net filled zone on F.Cu
def island(ref,cx,cy,gap):
    fp(ref,cx,cy,pad('1',0,0,'AC_L')); zone('', 'F.Cu', cx+0.5+gap, cy-2, cx+0.5+gap+4, cy+2)
pair('TISLAND',8.5,island,'R, isolated copper island (no-net zone)','AC_L','<no net> zone','R clearance')
# 6 filled SELV zone (GND) on F.Cu and on In2.Cu
def selvzone(layer):
    def f(ref,cx,cy,gap):
        fp(ref,cx,cy,pad('1',0,0,'OUT1',w=2.0,h=2.0,kind='tht',drill=1.0)); zone('GND',layer,cx+1.0+gap,cy-2,cx+1.0+gap+4,cy+2)
    return f
pair('TZONE_F',8.5,selvzone('F.Cu'),'R, filled SELV zone F.Cu','OUT1','GND zone','R clearance')
pair('TZONE_IN2',8.5,selvzone('In2.Cu'),'R, filled SELV zone In2.Cu (inner)','OUT1','GND zone','R clearance')
# 7 inner-layer conductor: In1.Cu GND track next to a THT AC_L pad
def inner(ref,cx,cy,gap):
    fp(ref,cx,cy,pad('1',0,0,'AC_L',w=2.0,h=2.0,kind='tht',drill=1.0)); x1=cx+1.0+gap+0.25
    extra.append('\t(segment (start %.3f %.3f) (end %.3f %.3f) (width 0.5) (layer "In1.Cu") (net "GND") (uuid "%s"))\n'%(x1,cy-2,x1,cy+2,U()))
pair('TR_INNER',8.5,inner,'R, inner layer In1.Cu track','AC_L','GND','R clearance')
# 8 mounting hardware: H-prefixed NPTH 3.2 (screw shank = accessible metal), gap to the hole edge
def hole(ref,cx,cy,gap):
    fps.append('\t(footprint "TEST:MH" (layer "F.Cu") (uuid "%s") (at %.3f %.3f)\n\t\t(property "Reference" "%s" (at 0 -3 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.1))))\n\t\t(pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask") (uuid "%s"))\n%s\t)\n'%(U(),cx,cy,ref,U(),U(),pad('1',1.6+gap+0.5,0,'COM')))
pair('HTEST',8.5,hole,'MAINS to mounting hardware (hole edge)','COM','NPTH H*','hole')
# 9 J1 unused spacer pads (ref J1, no net) - explicit evaluation
pair('J1SP_M',3.2,lambda ref,cx,cy,gap:fp('J1',cx,cy,pad('7',0,0,'AC_N')+pad('6',1.0+gap,0,'')),'J1.6 spacer to MAINS (F2)','AC_N','J1 no-net','J1.6')
pair('J1SP_S',8.5,lambda ref,cx,cy,gap:fp('J1',cx,cy,pad('6',0,0,'')+pad('20',1.0+gap,0,'GND')),'J1.6 spacer to SELV (as MAINS)','J1 no-net','GND','J1.6')
# 9b the two J1 spacers next to each other (10.16 mm in the real part): must NOT be flagged by the reinforced spacer rule
for exp in (False,):
    ref='J1SP_SP_PASS'; cx,cy=cell(); fp('J1',cx,cy,pad('6',0,0,'')+pad('8',1.0+5.0,0,'')); T(ref,'J1.6 to J1.8 (both floating spacers)','J1 no-net','J1 no-net',5.0,False,'',cx+5,cy)
# 10 SELV track inside the MAINS_ISO rule area, far from MAINS copper (rule-area keep-out positive control)
for exp in (True,False):
    ref='TISO_%s'%('FAIL' if exp else 'PASS'); cx,cy=cell(); fp(ref,cx,cy,pad('1',0,0,'AC_L'))
    x0,x1=cx-3,cx+30; pts='(xy %.3f %.3f) (xy %.3f %.3f) (xy %.3f %.3f) (xy %.3f %.3f)'%(x0,cy-9,x1,cy-9,x1,cy+9,x0,cy+9)
    extra.append('\t(zone (net "") (layers "F.Cu" "In1.Cu" "In2.Cu" "B.Cu") (uuid "%s") (name "MAINS_ISO") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no) (keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (placement (enabled no) (sheetname "")) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) (polygon (pts %s)))\n'%(U(),pts))
    xt=cx+20 if exp else cx+32   # FAIL: SELV track inside the area 19 mm from MAINS (> 8.5 mm); PASS: outside the area
    extra.append('\t(segment (start %.3f %.3f) (end %.3f %.3f) (width 0.25) (layer "B.Cu") (net "GND") (uuid "%s"))\n'%(xt,cy-2,xt,cy+2,U()))
    T(ref,'SELV track inside MAINS_ISO (keep-out), and rule area itself must not create a false creepage error','AC_L','GND track',19.5 if exp else 31.5,exp,'MAINS isolation map' if exp else '',cx+10,cy)
# 11 default clearance sanity
pair('TDEF',0.2,lambda ref,cx,cy,gap:fp(ref,cx,cy,pad('1',0,0,'+3V3')+pad('2',1.0+gap,0,'GND')),'Default 0.2 mm','+3V3','GND','clearance')
# 12 edge clearance
for k,(gap,exp) in enumerate(((0.9,True),(1.1,False))):
    ref='TEDGE_%s'%('FAIL' if exp else 'PASS'); fp(ref,5.0+0.5+gap,200+k*12,pad('1',0,0,'AC_N'))
    T(ref,'MAINS to board edge','AC_N','Edge.Cuts',gap,exp,'edge' if exp else '',5.0+0.5+gap,200+k*12)
W,H=200,225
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
pcb='(kicad_pcb\n\t(version 20260206)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n\t(general (thickness 1.6) (legacy_teardrops no))\n\t(paper "A3")\n'+layers+'\t(setup (pad_to_mask_clearance 0))\n'
pcb+='\t(gr_rect (start 5 5) (end %d %d) (stroke (width 0.1) (type default)) (fill no) (layer "Edge.Cuts") (uuid "%s"))\n'%(5+W,5+H,U())
pcb+=''.join(fps)+''.join(extra)+')\n'
open(os.path.join(HERE,'svc100_drc_testboard.kicad_pcb'),'w').write(pcb)
pro=json.load(open(os.path.join(HERE,'..','svc100_din_main_evt','svc100_din_main_evt.kicad_pro'))); pro['meta']['filename']='svc100_drc_testboard.kicad_pro'
open(os.path.join(HERE,'svc100_drc_testboard.kicad_pro'),'w').write(json.dumps(pro,indent=1))
open(os.path.join(HERE,'svc100_drc_testboard.kicad_dru'),'w').write(RULES)
json.dump(tests,open(os.path.join(HERE,'drc_testboard_expected.json'),'w'),indent=1); print(len(tests),'tests')
