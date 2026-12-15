#!/usr/bin/env python3
"""Write the EVT placement, MAINS copper, mounting holes, rule areas and pours into svc100_din_main_evt.kicad_pcb."""
import re,json,math,uuid,os
from shapely.geometry import box,LineString,Point
from shapely.ops import unary_union
os.chdir(os.path.dirname(os.path.abspath(__file__))); src=open('place_evt.py').read().split('# ---------------- group seeds')[0]; exec(src)
U=lambda:str(uuid.uuid4())
P={k:tuple(v) for k,v in json.load(open('positions_evt.json')).items()}
MT=json.load(open('mains_tracks.json')); LY={'F':'F.Cu','B':'B.Cu','1':'In1.Cu','2':'In2.Cu'}
s=open('main.kicad_pcb').read()
FB={'F.Cu':'B.Cu','F.Mask':'B.Mask','F.Paste':'B.Paste','F.SilkS':'B.SilkS','F.Fab':'B.Fab','F.CrtYd':'B.CrtYd','F.Adhes':'B.Adhes'}
def setpos(m):
    blk=m.group(0); ref=re.search(r'\(property "Reference" "([^"]+)"',blk).group(1)
    if ref not in P: return blk
    X,Y,a,b=P[ref]
    head,body=blk.split('\n',1)
    body=re.sub(r'\A([\s\S]*?\n\t\t\(at )[-\d.]+ [-\d.]+(?: [-\d.]+)?\)',lambda q:q.group(1)+'%.3f %.3f %g)'%(X,Y,a),body,count=1)
    if b:
        body=re.sub(r'"(F\.(?:Cu|Mask|Paste|SilkS|Fab|CrtYd|Adhes))"',lambda q:'"%s"'%FB[q.group(1)],body)
        body=re.sub(r'\((start|end|center|mid|xy) ([-\d.]+) ([-\d.]+)\)',lambda q:'(%s %g %s)'%(q.group(1),-float(q.group(2)),q.group(3)),body)
        body=body.replace('(justify left)','(justify right)') if False else body
    if b:
        out=[]; i=0
        for m2 in re.finditer(r'\(effects',body):
            pass
        k=0; res=''
        while True:
            j=body.find('(effects',k)
            if j<0: res+=body[k:]; break
            # find the end of the (font ...) block inside effects and insert justify mirror after it
            f=body.find('(font',j); d=0; e=f
            while True:
                if body[e]=='(': d+=1
                elif body[e]==')':
                    d-=1
                    if d==0: break
                e+=1
            res+=body[k:e+1]+(' (justify mirror)' if '(justify' not in body[e+1:e+40] else ''); k=e+1
        body=res
    def padfix(q):
        x=float(q.group(2)); x=-x if b else x; ang=(float(q.group(4) or 0)*(-1 if b else 1)+a)%360
        return '%s(at %g %s %g)'%(q.group(1),x,q.group(3),ang)
    body=re.sub(r'(\(pad "[^"]*" \w+ \w+\s*)\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',padfix,body)
    body=re.sub(r'(\(property "(?:Reference|Value)" "[^"]*"\s*)\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',lambda q:'%s(at %g %s %g)'%(q.group(1),(-1 if b else 1)*float(q.group(2)),q.group(3),a),body)
    return head+'\n'+body
s=re.sub(r'\t\(footprint "svc_din:[\s\S]*?\n\t\)\n',setpos,s)
add=[]
# MAINS copper
OWN={}
for r,p in P.items():
    for num,typ,*q in pads(r,*p):
        OWN.setdefault(pnet.get((r,num)),[]).append((typ,'B' if p[3] else 'F',q))
def snap(pt,net,layer):
    for typ,side,q in OWN.get(net,[]):
        if (typ!='smd' or side==layer) and q[0]-0.4<=pt[0]<=q[2]+0.4 and q[1]-0.4<=pt[1]<=q[3]+0.4: return ((q[0]+q[2])/2,(q[1]+q[3])/2)
    return None
for t in MT['tracks']:
    pts=[tuple(x) for x in t['pts']]
    for end in (0,-1):
        c=snap(pts[end],t['net'],t['layer'])
        if c and c!=pts[end]:
            if end==0: pts.insert(0,c)
            else: pts.append(c)
    t['pts']=pts
    for (x1,y1),(x2,y2) in zip(t['pts'],t['pts'][1:]):
        if (x1,y1)!=(x2,y2): add.append('\t(segment (start %.3f %.3f) (end %.3f %.3f) (width 1.0) (layer "%s") (net "%s") (uuid "%s"))\n'%(x1,y1,x2,y2,LY[t['layer']],t['net'],U()))
for n,x,y in MT['vias']: add.append('\t(via (at %.3f %.3f) (size 1.2) (drill 0.6) (layers "F.Cu" "B.Cu") (net "%s") (uuid "%s"))\n'%(x,y,n,U()))
# mounting holes (board-only, NPTH M3) - enclosure screws
for i,(hx,hy) in enumerate(holesK):
    add.append('\t(footprint "svc_din:MountingHole_3.2mm_M3" (layer "F.Cu") (uuid "%s") (at %.3f %.3f)\n\t\t(property "Reference" "H%d" (at 0 -3.5 0) (layer "F.SilkS") (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))\n\t\t(property "Value" "M3 enclosure screw" (at 0 3.5 0) (layer "F.Fab") (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))\n\t\t(attr exclude_from_pos_files exclude_from_bom board_only)\n\t\t(fp_circle (center 0 0) (end 4 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "%s"))\n\t\t(fp_circle (center 0 0) (end 4.9 0) (stroke (width 0.05) (type solid)) (fill no) (layer "B.CrtYd") (uuid "%s"))\n\t\t(pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask") (uuid "%s"))\n\t)\n'%(U(),hx,hy,i+1,U(),U(),U(),U(),U()))
def poly(g):
    return ' '.join('(xy %.3f %.3f)'%(x,y) for x,y in list(g.exterior.coords)[:-1])
def rulearea(name,layers,geom,keep):
    gs=[geom] if geom.geom_type=='Polygon' else list(geom.geoms)
    for k,g in enumerate(gs):
        g=g.simplify(0.05)
        add.append('\t(zone (net "") (layers %s) (uuid "%s") (name "%s") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no) (keepout %s) (placement (enabled no) (sheetname "")) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) (polygon (pts %s)))\n'%(' '.join('"%s"'%l for l in layers),U(),name,keep,poly(g)))
# MAINS isolation map: MAINS copper (pads + tracks) grown by 8.5 mm, all copper layers: no pour, no SELV copper (DRC rule)
mcop=[box(*q) for r,p in P.items() for num,typ,*q in pads(r,*p) if pnet.get((r,num)) in MAINS or str(pnet.get((r,num))).startswith('unconnected-(J1')]
mcop+=[LineString(t['pts']).buffer(0.5) for t in MT['tracks'] if len(t['pts'])>1]+[Point(x,y).buffer(0.6) for n,x,y in MT['vias']]
iso=unary_union(mcop).buffer(8.5,resolution=8).intersection(box(CX-W/2,CY-H/2,CX+W/2,CY+H/2))
rulearea('MAINS_ISO',['F.Cu','In1.Cu','In2.Cu','B.Cu'],iso,'(tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)')
json.dump({'mains_iso_area_mm2':round(iso.area,1)},open('iso_stats.json','w'))
# enclosure keep-outs
ribs=unary_union([box(*k) for k in ribK]).intersection(box(CX-W/2,CY-H/2,CX+W/2,CY+H/2))
rulearea('ENCL_BOTTOM_SUPPORTS',['B.Cu'],ribs,'(tracks allowed) (vias allowed) (pads allowed) (copperpour allowed) (footprints not_allowed)')
# pours: In1.Cu GND reference plane, In2.Cu +3V3, outer GND (fills respect MAINS rules and MAINS_ISO)
O=box(CX-W/2+0.5,CY-H/2+0.5,CX+W/2-0.5,CY+H/2-0.5)
for net,layer,prio in (('GND','In1.Cu',0),('+3V3','In2.Cu',0),('GND','F.Cu',0),('GND','B.Cu',0)):
    add.append('\t(zone (net "%s") (layer "%s") (uuid "%s") (name "%s_%s") (hatch edge 0.5) (priority %d) (connect_pads (clearance 0.25)) (min_thickness 0.25) (filled_areas_thickness no) (fill (thermal_gap 0.4) (thermal_bridge_width 0.4) (island_removal_mode 1) (island_area_min 4)) (polygon (pts %s)))\n'%(net,layer,U(),net.replace('+',''),layer.replace('.',''),prio,poly(O)))
s=s.replace('\t\t(pad_to_mask_clearance 0)\n','\t\t(pad_to_mask_clearance 0)\n',1)
s=s.rstrip()
assert s.endswith(')'); s=s[:-1]+''.join(add)+')\n'
open('svc100_din_main_evt.kicad_pcb','w').write(s)
print('written', len(add),'items; iso area',round(iso.area))
