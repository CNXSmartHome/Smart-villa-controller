#!/usr/bin/env python3
"""RD-29: search RV1 poses (top side) for >= 2.0 mm body gaps to K1, J1, F1, PS1, RV2 (3D bodies as in gen_case_evt.py),
while keeping the layout rules: RV1 pads >= 3.3 mm from other-class MAINS pads, >= 8.7 mm from SELV pads, courtyard free."""
import cadquery as cq, glob, os, json, math, itertools, sys
sys.path.insert(0,'/tmp/w/evt'); os.chdir('/tmp/w/evt')
exec(open('place_evt.py').read().split('# ---------------- group seeds')[0])
os.chdir('/tmp/w/case')
P={k:tuple(v) for k,v in json.load(open('/tmp/w/evt/positions_evt.json')).items()}
MODELS='/mnt/user-data/uploads/3dmodels'; ZT=7.5+1.6
DIM={'Fuse_Schurter_UMT-H_5.3x16.0mm':[(0,0,0,15.4,5.35,5.35)],'RV_Disc_D15.5mm_W11mm_P7.5mm':[(3.75,-3.35,0,17.0,11.0,22.0)],'RV_Disc_D9mm_W4.5mm_P5mm':None,
'Converter_ACDC_MeanWell_IRM-10-xx_THT':[(19.25,-1.5,0,45.7,25.4,21.5)]}
FPN={'K1':'Relay_SPST_Omron_G5NB','J1':'TerminalBlock_Phoenix_MKDS-1,5-9-5.08_1x09_P5.08mm_Horizontal','F1':'Fuse_Schurter_UMT-H_5.3x16.0mm','PS1':'Converter_ACDC_MeanWell_IRM-10-xx_THT','RV2':'RV_Disc_D9mm_W4.5mm_P5mm','RV1':'RV_Disc_D15.5mm_W11mm_P7.5mm'}
def body(fp):
    if DIM.get(fp):
        w=None
        for x,y,z,dx,dy,dz in DIM[fp]: q=cq.Workplane('XY').box(dx,dy,dz,centered=(True,True,False)).translate((x,y,z)); w=q if w is None else w.union(q)
        return w
    h=glob.glob(os.path.join(MODELS,'*',glob.escape(fp)+'.step'))[0]
    return cq.Workplane(obj=cq.Compound.makeCompound(cq.importers.importStep(h).solids().vals()))
def place(fp,X,Y,rot): return body(fp).rotate((0,0,0),(0,0,1),rot).translate((X-100,82.5-Y,ZT))
NB={r:place(FPN[r],*P[r][:3]).val() for r in ('K1','J1','F1','PS1','RV2')}
RVB=body(FPN['RV1'])
X0,Y0,R0=P['RV1'][:3]
SELV=[q for r,p in P.items() if r!='RV1' for num,typ,*q in pads(r,*p) if pnet.get((r,num)) not in MAINS and pnet.get((r,num)) and not str(pnet.get((r,num))).startswith('unconnected')]
OTH=[(pnet.get((r,num)),q) for r,p in P.items() if r!='RV1' for num,typ,*q in pads(r,*p) if pnet.get((r,num)) in MAINS]
def rd(a,b): return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
occ=[(r,bb(r,p,0)) for r,p in P.items() if r!='RV1' and not p[3]]
res=[]
for ra in (0,90,180,270):
    for dx in [i*0.5 for i in range(-8,9)]:
        for dy in [i*0.5 for i in range(-8,9)]:
            X,Y=X0+dx,Y0+dy; pp=pads("RV1",X,Y,ra)
            c=bb("RV1",(X,Y,ra,False),0)
            if c[0]<50.5 or c[2]>149.5 or c[1]<40.5 or c[3]>124.5: continue
            if any(rd(c,o)<0.01 for r,o in occ): continue
            if any(rd(q[2:],s)<8.7 for q in pp for s in SELV): continue
            if any(rd(q[2:],o)<3.3 for q in pp for n,o in OTH if n!=pnet.get(('RV1',q[0]))): continue
            res.append((X,Y,ra))
print('candidate poses (rules ok):',len(res))
best=[]
for X,Y,rot in res:
    b=RVB.rotate((0,0,0),(0,0,1),rot).translate((X-100,82.5-Y,ZT)).val()
    g={r:b.distance(v) for r,v in NB.items()}
    best.append((min(g.values()),X,Y,rot,{k:round(v,2) for k,v in g.items()}))
best.sort(reverse=True)
for x in best[:8]: print(x)
b=RVB.rotate((0,0,0),(0,0,1),R0).translate((X0-100,82.5-Y0,ZT)).val(); print('current',{r:round(b.distance(v),2) for r,v in NB.items()})
json.dump(best[:20],open('rv1_search.json','w'))
