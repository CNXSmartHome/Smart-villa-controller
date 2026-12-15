#!/usr/bin/env python3
"""Mains/SELV insulation map of the EVT main board (top view, all copper layers). Red = MAINS copper (pads, tracks per layer, vias),
pink = MAINS_ISO keep-out (MAINS copper + 8.5 mm, all layers, no SELV copper or pour), grey = SELV pads, dashed = enclosure screws."""
import json,os
from shapely.geometry import box,LineString,Point
from shapely.ops import unary_union
os.chdir(os.path.dirname(os.path.abspath(__file__))); exec(open('place_evt.py').read().split('# ---------------- group seeds')[0])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P={k:tuple(v) for k,v in json.load(open('positions_evt.json')).items()}; MT=json.load(open('mains_tracks.json'))
mcop=[box(*q) for r,p in P.items() for num,typ,*q in pads(r,*p) if pnet.get((r,num)) in MAINS or str(pnet.get((r,num))).startswith('unconnected-(J1')]
mcop+=[LineString(t['pts']).buffer(0.5) for t in MT['tracks'] if len(t['pts'])>1]+[Point(x,y).buffer(0.6) for n,x,y in MT['vias']]
iso=unary_union(mcop).buffer(8.5,resolution=8).intersection(box(CX-W/2,CY-H/2,CX+W/2,CY+H/2))
fig,ax=plt.subplots(figsize=(13,11.5))
ax.add_patch(plt.Rectangle((CX-W/2,CY-H/2),W,H,fill=False,lw=2))
for g in ([iso] if iso.geom_type=='Polygon' else iso.geoms):
    x,y=g.exterior.xy; ax.fill(x,y,color='#f6c6c6',alpha=.6,lw=0)
lc={'F':'#c00000','B':'#2050c0','1':'#d08000','2':'#008060'}
for t in MT['tracks']:
    if len(t['pts'])>1:
        xs,ys=zip(*t['pts']); ax.plot(xs,ys,color=lc.get(str(t.get('layer','F'))[0],'r'),lw=2.2,solid_capstyle='round')
for n,x,y in MT['vias']: ax.add_patch(plt.Circle((x,y),0.6,color='k'))
for r,p in P.items():
    for num,typ,*q in pads(r,*p):
        net=pnet.get((r,num)); m=net in MAINS or str(net).startswith('unconnected-(J1')
        ax.add_patch(plt.Rectangle((q[0],q[1]),q[2]-q[0],q[3]-q[1],color='red' if m else '#999999',alpha=.85 if m else .35,lw=0))
for r in ('J1','F1','F2','RV1','RV2','RV3','RV4','RV5','K1','K2','K3','K4','PS1'):
    if r in P: ax.text(P[r][0],P[r][1],r,fontsize=8,ha='center',va='center',weight='bold')
for hx,hy in holesK: ax.add_patch(plt.Circle((hx,hy),1.6,fill=False,color='k')); ax.add_patch(plt.Circle((hx,hy),1.6+6.4,fill=False,ls='--',color='k'))
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([],[],color=lc[k],lw=3,label=l) for k,l in (('F','MAINS track F.Cu'),('B','MAINS track B.Cu'),('1','MAINS track In1.Cu'),('2','MAINS track In2.Cu'))]+
 [plt.Rectangle((0,0),1,1,color='#f6c6c6',label='MAINS_ISO: MAINS + 8.5 mm, all layers'),plt.Rectangle((0,0),1,1,color='red',label='MAINS pad (incl. J1 spacer pads)'),plt.Rectangle((0,0),1,1,color='#999999',alpha=.4,label='SELV pad'),Line2D([],[],color='k',ls='--',label='screw + 6.4 mm (MAINS hole rule)')],loc='lower right',fontsize=8)
ax.set_xlim(CX-W/2-2,CX+W/2+2); ax.set_ylim(CY+H/2+2,CY-H/2-2); ax.set_aspect('equal')
ax.set_title('SVC-100 DIN EVT-R2 main PCB - Mains/SELV insulation map (top view, KiCad coordinates, mm). Boundary crossed only by K1-K4 (coil/contact) and PS1 (AC/DC).')
plt.tight_layout(); plt.savefig('INSULATION-MAP.png',dpi=130); print('ok',round(iso.area,1))
