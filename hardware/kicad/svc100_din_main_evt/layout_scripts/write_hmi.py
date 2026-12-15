#!/usr/bin/env python3
"""HMI PCB (separate manufacturing project, 87 x 24 mm, 2 layers). Positions follow the R1.2 enclosure: LED light
pipes at HX, button at BTN, J7 header under the board at HJ, four M2 screw holes at HB (all relative to the HMI centre)."""
import re,json,math,uuid,xml.etree.ElementTree as ET
U=lambda:str(uuid.uuid4())
FD=json.load(open('footprint_data.json')); PL=json.load(open('placement.json'))['hmi']
net=ET.parse('hmi.net').getroot(); fpn={c.get('ref'):c.findtext('footprint') for c in net.iter('comp')}
CX,CY=100.0,82.5; ox=PL['center'][0]
K=lambda x,y:(CX+x-ox,CY-y)
P={}
for i,x in enumerate(PL['leds']): P['D4%d'%i]=(*K(x,0),0,False); P['R14%d'%i]=(*K(x,-4.0),0,False)
P['SW2']=(*K(PL['button'],0),0,False)
P['J7']=(*K(-3.5-9.0,6.5),0,True)      # header centre at HJ: pin 1 at -9 mm (10 pins, 2.0 mm pitch)
P['J8']=(*K(-14.0,-7.0),90,False)
s=open('hmi.kicad_pcb').read()
exec(open('write_board.py').read().split("def setpos(m):")[1].split("s=re.sub(r'\\t\\(footprint")[0].join(["def setpos(m):",""]) if False else '')
FB={'F.Cu':'B.Cu','F.Mask':'B.Mask','F.Paste':'B.Paste','F.SilkS':'B.SilkS','F.Fab':'B.Fab','F.CrtYd':'B.CrtYd','F.Adhes':'B.Adhes'}
def setpos(m):
    blk=m.group(0); ref=re.search(r'\(property "Reference" "([^"]+)"',blk).group(1)
    if ref not in P: return blk
    X,Y,a,b=P[ref]; head,body=blk.split('\n',1)
    body=re.sub(r'\A([\s\S]*?\n\t\t\(at )[-\d.]+ [-\d.]+(?: [-\d.]+)?\)',lambda q:q.group(1)+'%.3f %.3f %g)'%(X,Y,a),body,count=1)
    if b:
        body=re.sub(r'"(F\.(?:Cu|Mask|Paste|SilkS|Fab|CrtYd|Adhes))"',lambda q:'"%s"'%FB[q.group(1)],body)
        body=re.sub(r'\((start|end|center|mid|xy) ([-\d.]+) ([-\d.]+)\)',lambda q:'(%s %g %s)'%(q.group(1),-float(q.group(2)),q.group(3)),body)
    def padfix(q):
        x=float(q.group(2)); x=-x if b else x; ang=(float(q.group(4) or 0)*(-1 if b else 1)+a)%360
        return '%s(at %g %s %g)'%(q.group(1),x,q.group(3),ang)
    body=re.sub(r'(\(pad "[^"]*" \w+ \w+\s*)\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',padfix,body)
    return head+'\n'+body
s=re.sub(r'\t\(footprint "svc_din:[\s\S]*?\n\t\)\n',setpos,s)
add=[]
for i,(hx,hy) in enumerate(PL['holes']):
    X,Y=K(hx,hy)
    add.append('\t(footprint "svc_din:MountingHole_2.2mm_M2" (layer "F.Cu") (uuid "%s") (at %.3f %.3f)\n\t\t(property "Reference" "H%d" (at 0 -2.5 0) (layer "F.SilkS") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.12))))\n\t\t(property "Value" "M2 cover screw" (at 0 2.5 0) (layer "F.Fab") (uuid "%s") (effects (font (size 0.8 0.8) (thickness 0.12))))\n\t\t(attr exclude_from_pos_files exclude_from_bom board_only)\n\t\t(fp_circle (center 0 0) (end 2.6 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "%s"))\n\t\t(fp_circle (center 0 0) (end 3.1 0) (stroke (width 0.05) (type solid)) (fill no) (layer "B.CrtYd") (uuid "%s"))\n\t\t(pad "" np_thru_hole circle (at 0 0) (size 2.2 2.2) (drill 2.2) (layers "*.Cu" "*.Mask") (uuid "%s"))\n\t)\n'%(U(),X,Y,i+1,U(),U(),U(),U(),U()))
O='(xy %g %g) (xy %g %g) (xy %g %g) (xy %g %g)'%(CX-43,CY-11.5,CX+43,CY-11.5,CX+43,CY+11.5,CX-43,CY+11.5)
add.append('\t(zone (net "H_GND") (layer "B.Cu") (uuid "%s") (name "H_GND_B") (hatch edge 0.5) (connect_pads (clearance 0.25)) (min_thickness 0.25) (filled_areas_thickness no) (fill (thermal_gap 0.4) (thermal_bridge_width 0.4)) (polygon (pts %s)))\n'%(U(),O))
s=s.rstrip(); s=s[:-1]+''.join(add)+')\n'
open('svc100_din_hmi_evt.kicad_pcb','w').write(s); json.dump({k:list(v) for k,v in P.items()},open('positions_hmi.json','w'),indent=0); print('ok',len(P))
