#!/usr/bin/env python3
"""SVC-100 EVT-R5 RD-51 concept B: internal nose-mounted WIZ850io + adapter, front RJ45 opening, WiFi blanking insert.
Coordinates = gen_case_evt.py: X width, +Y mains side, Z out of the rail; PCB top z = 9.1; cover outer front z = 62, inner 60.
WIZ850io (manufacturer drawing, reviewer-read + datasheet text): PCB 23 x 25.75 x 1.6, RJ45 13.61 high x 16.10 wide,
header rows 20.32 apart, 2.54 pitch, pin 6.00 + spacer 2.54, RJ45 front edge -> first header pin 9.10 (derived).
Module PCB vertical (normal = X), RJ45 towards +X wall side? no: RJ45 sits on the module face that points +X and plugs along +Z.
Usage: python3 gen_lan_nose_r5.py  (needs svc100_din_assembly.step, svc100_din_cover.step from gen_case_evt.py)"""
import cadquery as cq, json, math
from cadquery import exporters as ex
def box(x0,x1,y0,y1,z0,z1): return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
import os
VAR=os.environ.get('VAR','B2')
INW=50.5 if VAR=='B2' else 41.75-0.5   # B2: right inner wall (needs H3 screw post moved); B1: left of H3 post (45.5,-2) d7.5
CLR=0.5
# ---- module stack along X (from the side wall inwards)
RJ_X1=INW-CLR; RJ_X0=RJ_X1-13.61                 # RJ45 body
PCB_X1=RJ_X0; PCB_X0=PCB_X1-1.6                   # module PCB
SP_X0=PCB_X0-2.54                                 # plastic spacer of the module header
PIN_X0=SP_X0-6.0                                  # pin tips
SOCK_H=8.5                                        # Wurth 61300611821 female header body height (A, typical 8.5 mm)
AD_X1=SP_X0-SOCK_H; AD_X0=AD_X1-1.6               # adapter PCB (sockets on its +X face)
# ---- along Z: RJ45 front recessed 1.0 mm behind the outer face (wall 2 mm, inner face z = 60)
FRONT=60.0
MZ1=FRONT; MZ0=MZ1-25.75                          # module outline along Z
PIN1_Z=FRONT-9.10                                 # first header pin centre
PINS_Z=[PIN1_Z-2.54*i for i in range(6)]
YC=0.0; Y_ROW=(YC-10.16,YC+10.16)                 # header rows 20.32 apart
mod=box(PCB_X0,PCB_X1,YC-11.5,YC+11.5,MZ0,MZ1-1.0).union(box(RJ_X0,RJ_X1,YC-8.05,YC+8.05,FRONT-21.0,FRONT))  # RJ45 21 mm deep (A)
for y in Y_ROW: mod=mod.union(box(SP_X0,PCB_X0,y-1.27,y+1.27,PINS_Z[-1]-1.27,PINS_Z[0]+1.27))
# adapter PCB 32 x 37 (KiCad svc100_lan_adapter: sockets 3.0 mm below its top edge, J1 box header near the bottom edge)
AZ1=PIN1_Z+3.0; AZ0=AZ1-37.0
adp=box(AD_X0,AD_X1,YC-16,YC+16,AZ0,AZ1)
for y in Y_ROW: adp=adp.union(box(AD_X1,SP_X0,y-1.27,y+1.27,PINS_Z[-1]-1.27,PINS_Z[0]+1.27))
J1Z0=AZ1-35.68; J1Z1=AZ1-25.78                    # box header courtyard rows (adapter v 125.78..135.68)
j1=box(AD_X1,AD_X1+9.0,YC-15.0,YC+14.0,J1Z0,J1Z1)
# bracket: 2 mm PA66-GF plate behind the adapter, two arms to the cover side wall (below the module), 2 x M2.5 into adapter corners
BZ0=27.0; br=box(AD_X0-2.0,AD_X0,YC-16,YC+16,BZ0,AZ1-1.0).union(box(AD_X0-2.0,(50.5 if VAR=='B2' else INW),YC-16,YC-13,BZ0,BZ0+3)).union(box(AD_X0-2.0,(50.5 if VAR=='B2' else INW),YC+13,YC+16,BZ0,BZ0+3))   # side-wall hung
# front opening for the plug + latch (RJ45 16.1 x 13.61 + 0.3 per side) and WiFi-SKU blanking insert
OPEN=(RJ_X0-0.3,RJ_X1+0.3,YC-8.35,YC+8.35)
cover=cq.importers.importStep('svc100_din_cover.step')
cover_lan=cover.cut(box(OPEN[0],OPEN[1],OPEN[2],OPEN[3],59.0,63.0))
blank=box(OPEN[0]+0.1,OPEN[1]-0.1,OPEN[2]+0.1,OPEN[3]-0.1,60.0,62.0).union(box(OPEN[0]-1.5,OPEN[1]+1.5,OPEN[2]-1.5,OPEN[3]+1.5,58.8,60.0))
plug=box(RJ_X0+0.2,RJ_X1-0.2,YC-6.9,YC+6.9,FRONT-8,FRONT+30)   # RJ45 plug + boot, 8 mm engagement (A)
# HMI board as built (EVT-R3): 87 x 24 centred (-3.5, 0), z 54.4..56.0, LED/button parts to the front face
hmi=box(-47,40,-12,12,54.4,56.0)
hmi_cut_x=PCB_X0-1.0        # HMI right edge needed so the LAN stack passes the HMI plane
hmi_mod=box(-47,hmi_cut_x,-12,12,54.4,56.0)
bodies=dict(module=mod,adapter=adp,J1_box_header=j1,bracket=br,plug=plug)
asm=cq.importers.importStep('svc100_din_assembly.step').solids().vals()
res={}
def vol(a,b):
    try: return a.intersect(b).val().Volume()
    except Exception: return 0.0
for n,b in bodies.items():
    res[n]={'HMI (as built)':round(vol(b,hmi),2),'HMI (right edge cut)':round(vol(b,hmi_mod),2),'cover (with opening)':round(vol(b,cover_lan),2) if n!='bracket' else 'attached'}
    hits=[]
    for i,s in enumerate(asm):
        v=vol(b,cq.Workplane(obj=s))
        if v>0.01:
            bb=s.BoundingBox(); hits.append(dict(solid=i,vol=round(v,2),bbox=[round(bb.xmin,1),round(bb.xmax,1),round(bb.ymin,1),round(bb.ymax,1),round(bb.zmin,1),round(bb.zmax,1)]))
    res[n]['assembly hits']=hits
def hitbb(a,b):
    try:
        v=a.intersect(b).val(); bb=v.BoundingBox(); return [round(bb.xmin,1),round(bb.xmax,1),round(bb.ymin,1),round(bb.ymax,1),round(bb.zmin,1),round(bb.zmax,1)]
    except Exception: return None
res['cover hit bbox']=dict(module=hitbb(mod,cover_lan),plug=hitbb(plug,cover_lan))
print('cover hits',res['cover hit bbox'])
res['geometry']=dict(RJ45_x=[round(RJ_X0,2),round(RJ_X1,2)],module_pcb_x=[round(PCB_X0,2),round(PCB_X1,2)],adapter_x=[round(AD_X0,2),round(AD_X1,2)],adapter_z=[round(AZ0,2),round(AZ1,2)],
    module_z=[round(MZ0,2),round(MZ1,2)],opening=[round(v,2) for v in OPEN],HMI_right_edge_now=40.0,HMI_right_edge_required=round(hmi_cut_x,2),bracket_x0=round(AD_X0-2.0,2))
json.dump(res,open('lan_nose_interference_r5_'+VAR+'.json','w'),indent=1)
print(json.dumps(res['geometry'],indent=1))
for n in bodies: print(n,res[n]['HMI (as built)'],res[n]['HMI (right edge cut)'],res[n]['cover (with opening)'],[(h['solid'],h['vol'],h['bbox']) for h in res[n]['assembly hits']])
ex.export(cover_lan,'svc100_din_cover_lan_r5_'+VAR+'.step'); ex.export(blank,'svc100_din_rj45_blank_insert_r5_'+VAR+'.step'); ex.export(br,'svc100_din_lan_bracket_r5_'+VAR+'.step')
a=cq.Assembly(); a.add(cover_lan,name='cover_lan',color=cq.Color(.8,.8,.82,.4)); a.add(mod,name='WIZ850io',color=cq.Color(.1,.3,.7)); a.add(adp,name='adapter',color=cq.Color(.05,.4,.25))
a.add(j1,name='J1',color=cq.Color(.1,.1,.1)); a.add(br,name='bracket',color=cq.Color(.6,.6,.6)); a.add(hmi,name='HMI_as_built',color=cq.Color(.9,.2,.2))
a.save('svc100_din_lan_nose_assembly_r5_'+VAR+'.step')
