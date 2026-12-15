#!/usr/bin/env python3
"""SVC-100 DIN EVT-R2 layout check (RD-28 J6 + harness, RD-29 RV1 + barrier opening) (R1.2 enclosure unchanged, part positions from the EVT KiCad board). R1.2 enclosure, 6 modules, DIN 43880-style profile. Units mm.  pip install cadquery ; python3 gen_case.py
X = width, +Y = top (mains side), Z = out of the rail. Z=0 is the face that sits on the rail."""
import cadquery as cq, itertools, json, sys, glob, os, math
MODELS=sys.argv[1] if len(sys.argv)>1 else '/mnt/user-data/uploads/3dmodels'
from cadquery import exporters as ex
W,H=105.0,90.0; T=2.0; FL=2.5               # outer size, wall, floor
PCB_W,PCB_H,PCB_T=100.0,85.0,1.6; ZB=7.5; ZT=ZB+PCB_T
SPLIT=ZT; SH=35.0; D=62.0; NOSE=44.6         # split plane, shoulder height, total depth, nose height (45 mm slot)
HOLES=[(46,38.3),(-45,-36),(45.5,-2)]
CL=0.25
def box(x,y,z0,dx,dy,dz): return cq.Workplane('XY').box(dx,dy,dz,centered=(True,True,False)).translate((x,y,z0))
def cyl(x,y,z0,d,h): return cq.Workplane('XY').circle(d/2).extrude(h).translate((x,y,z0))
# ---- components: KiCad STEP where the library has one ('STEP'), else solid built from manufacturer drawing ('DIM')
J1P=[-43.6+5.08*i for i in range(9)]; USED=[0,2,4,5,6,7,8]   # left->right L - N - COM 1 2 3 4 = pads 9..1
J2P=[-22.5+3.5*i for i in range(3)]; J3P=[-10.25+3.5*i for i in range(8)]   # R1.2: 2 mm left, 1.75 mm wall to the USB window
PLACE={ # ref:(footprint, origin x, origin y, rotation ccw) board coordinates, Y up
'J1':('TerminalBlock_Phoenix_MKDS-1,5-9-5.08_1x09_P5.08mm_Horizontal',-2.96,37.7,180),'F1':('Fuse_Schurter_UMT-H_5.3x16.0mm',-39.3,27.2,0),'F2':('Fuse_Schurter_UMT-H_5.3x16.0mm',31.8,27.2,0),
'RV1':('RV_Disc_D15.5mm_W11mm_P7.5mm',-24.35,29.15,0),'PS1':('Converter_ACDC_MeanWell_IRM-10-xx_THT',-32.8,15.35,-90),
**{'K%d'%(i+1):('Relay_SPST_Omron_G5NB',-14.35+10*i,.45,90) for i in range(4)},
**{'RV%d'%(i+2):('RV_Disc_D9mm_W4.5mm_P5mm',x-1.05,23.7,90) for i,x in enumerate((-9.4,-2,8,17.8))},
'J2':('TerminalBlock_Phoenix_PT-1,5-3-3.5-H_1x03_P3.50mm_Horizontal',J2P[0],-37.5,0),'J3':('TerminalBlock_Phoenix_PT-1,5-8-3.5-H_1x08_P3.50mm_Horizontal',J3P[0],-37.5,0),
'J4':('RJ45_Hanrun_HR911105A_Horizontal',33.76,-26.74,0),'J5':('USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal',23.5,-39.8,0),'J6':('JST_PH_B10B-PH-K_1x10_P2.00mm_Vertical',-7,-29.7,0),
'U2':('ESP32-WROOM-32UE',10,-16.8,0),'U3':('SOIC-16_3.9x9.9mm_P1.27mm',-5,-15.2,0),'U4':('SOIC-8_3.9x4.9mm_P1.27mm',-17,-28,0),'U6':('LQFP-48_7x7mm_P0.5mm',36.5,-12,0),'U8':('SOT-23-6',24.3,-32.6,0),
**{'U%d'%(11+i):('SMDIP-4_W7.62mm',25,-9.5-5.9*i,0) for i in range(4)},'C1':('CP_Elec_8x10.5',-14.6,-9.5,0),'C8':('CP_Elec_6.3x5.8',-5.5,-5.9,90),'BT1':('BatteryHolder_Keystone_3000_1x12mm',39.2,8.5,0)}
# ---- EVT: take part origins from the EVT KiCad placement (KiCad X,Y,rot,bottom -> board x=X-100, y=82.5-Y)
import json as _j
_E=_j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'positions_evt.json')))
BOTTOM=set()
for _r in list(PLACE):
    if _r in _E:
        _X,_Y,_a,_b=_E[_r]; PLACE[_r]=(PLACE[_r][0],round(_X-100,3),round(82.5-_Y,3),_a)
        if _b: BOTTOM.add(_r)
DIM={ # local solid in footprint coords with Y up, z from PCB top
'Fuse_Schurter_UMT-H_5.3x16.0mm':[(0,0,0,15.4,5.35,5.35)],'RV_Disc_D15.5mm_W11mm_P7.5mm':[(3.75,-3.35,0,17.0,11.0,22.0)],
'Converter_ACDC_MeanWell_IRM-10-xx_THT':[(19.25,-1.5,0,45.7,25.4,21.5)]+[(x,y,-4.5,1,1,4.6) for x,y in ((0,0),(0,-10.75),(38.5,-10.75),(38.5,-2.75))],
'RJ45_Hanrun_HR911105A_Horizontal':[(4.44,-6.61,0,16.04,21.3,13.5)],'ESP32-WROOM-32UE':[(0,0,0,18,19.2,3.2)]}
SRC={}; parts={}
for ref,(fp,ox,oy,rot) in PLACE.items():
    alias={'CP_Elec_6.3x5.8':'CP_Elec_6.3x5.4'}.get(fp,fp); h=glob.glob(os.path.join(MODELS,'*',glob.escape(alias)+'.step'))
    if fp in DIM:
        w=None
        for x,y,z,dx,dy,dz in DIM[fp]: q=cq.Workplane('XY').box(dx,dy,dz,centered=(True,True,False)).translate((x,y,z)); w=q if w is None else w.union(q)
        SRC[ref]='DIM'
    else: w=cq.Workplane(obj=cq.Compound.makeCompound(cq.importers.importStep(h[0]).solids().vals())); SRC[ref]='STEP'
    if ref in BOTTOM: parts[ref]=w.rotate((0,0,0),(0,1,0),180).rotate((0,0,0),(0,0,1),rot).translate((ox,oy,ZB))   # bottom side: mirrored, hangs below the PCB
    else: parts[ref]=w.rotate((0,0,0),(0,0,1),rot).translate((ox,oy,ZT))
def bar(p,q,d): # round segment
    v=cq.Vector(*q)-cq.Vector(*p); return cq.Workplane(obj=cq.Solid.makeCylinder(d/2,v.Length,cq.Vector(*p),v))
def route(P,d):
    w=bar(P[0],P[1],d)
    for a_,b_ in zip(P[1:],P[2:]): w=w.union(cq.Workplane('XY').sphere(d/2).translate(a_)).union(bar(a_,b_,d))
    return w
SMA=(-33,21.0); OPT={}
# cables, screws, mating plugs (checked separately)
pcb=box(0,0,ZB,PCB_W,PCB_H,PCB_T)
for x,y in HOLES: pcb=pcb.cut(cyl(x,y,ZB-1,3.4,4))
hmi=box(-3.5,0,54.4,87,24,1.6); HX=[-36,-24,-6,2,10,18]; BTN=31
HB=[(-44,9),(37,9),(-44,-9),(37,-9)]
for x,y in HB: hmi=hmi.cut(cyl(x,y,54,2.4,3))
# ---- BASE
base=box(0,0,0,W,H,SPLIT).edges('|Z').fillet(1.5).cut(box(0,0,FL,W-2*T,H-2*T,SPLIT))
lip=box(0,0,SPLIT-2,W-2*T+0.01,H-2*T+0.01,1.8)
for x,y in HOLES:
    base=base.union(cyl(x,y,FL-.1,8.8,ZB-FL+.1).intersect(box(0,0,0,W-1,H-1,40))).cut(cyl(x,y,-1,3.4,20)).cut(cyl(x,y,-1,6.4,4.0))
for x,y,dx,dy in [(-49.6,30,2.6,16),(-49.6,-14,3,20),(49.6,16,3,14),(-20,41.6,30,3),(10,-41.7,20,3)]:
    base=base.union(box(x,y,FL-.1,dx,dy,ZB-FL+.1).intersect(box(0,0,0,W-1,H-1,40)))
# rail: fixed hook on +Y, sliding foot on -Y (35 x 7.5 rail, 1 mm lip)
hook=box(0,19.6,-3.6,60,3.6,3.7).union(box(0,17.2,-3.6,60,3.4,2.2))
base=base.union(hook)
FW=30.0
for s in(-1,1):
    base=base.union(box(s*(FW/2+2.3),-31.5,-3.9,4,26,4.0)).union(box(s*(FW/2+.8),-31.5,-5.1,7,26,1.3))
base=base.union(box(0,-31,-1.0,FW+1,24,1.1))                      # pad that carries the foot
base=base.cut(cyl(0,-34,-1.6,3.2,1.2)).cut(cyl(0,-28.5,-1.6,3.2,1.2)) # detent: open / locked
foot=box(0,-31.6,-3.5,FW-.5,34,2.2)  # lip reaches y=-14.6: 2.9 mm behind the rail edge
foot=foot.faces('<Z').edges('>Y').chamfer(1.2)
foot=foot.cut(box(0,-46.4,-4,10,1.6,4))                              # screwdriver slot
for s in(-1,1): foot=foot.cut(box(s*4,-30,-4,1,16,4))
foot=foot.cut(box(0,-22,-4,9,1,4)).union(cyl(0,-28.5,-1.4,2.6,.75))     # detent tongue + bump
# ---- COVER
outer=box(0,0,SPLIT,W,H,SH-SPLIT).edges('|Z').fillet(1.5).union(box(0,0,SPLIT,W,NOSE,D-SPLIT).edges('|X and >Z').fillet(1.2))
inner=box(0,0,SPLIT-1,W-2*T,H-2*T,SH-T-SPLIT+1).union(box(0,0,SPLIT-1,W-2*T,NOSE-2*T,D-T-SPLIT+1))
cover=outer.cut(inner)
for x,y in HOLES: # screw posts, self-tapping M3x12 from the back
    top=SH-T if abs(y)>NOSE/2 else D-T
    cover=cover.union(cyl(x,y,SPLIT,7.5,top-SPLIT+.2)).cut(cyl(x,y,SPLIT-1,2.6,13))
    if abs(x)>44: cover=cover.union(box((abs(x)+51)/2*(1 if x>0 else -1),y,SPLIT,51-abs(x)+1,3,top-SPLIT+.1)).cut(cyl(x,y,SPLIT-1,2.6,13))
for x,y in HB: cover=cover.union(cyl(x,y,56.0,6,D-T-56+.1)).cut(cyl(x,y,55,1.7,4.5))
yT,yB=H/2,-H/2
win=lambda x,y,z0,dx,dz: box(x,y,z0,dx,8,dz)
for i in USED: cover=cover.cut(win(J1P[i],yT,SPLIT-1,3.8,7.5)).cut(cyl(J1P[i],37.9,SH-5,4.2,10))
for p in J2P+J3P: cover=cover.cut(win(p,yB,SPLIT-1,2.7,6.8)).cut(cyl(p,-37.5,SH-5,3.1,10))
UX=23.5; cover=cover.cut(win(UX,yB,SPLIT-1,13.9,6.8)); base=base.cut(box(UX,yB,ZB-.8,13.9,5.2,10))   # clears 12.35 x 6.5 USB-C overmold
cover=cover.cut(win(38.2,yB,SPLIT-1,17.3,17.5))
cover=cover.cut(cq.Workplane('XZ').circle(3.25).extrude(8,both=True).translate((SMA[0],yB,SMA[1])))
for x in [v*4.0 for v in range(-11,12)]:           # 1.8 mm vents on both end walls, high up (chimney over PS1/relays)
    if abs(x-SMA[0])>6 and abs(x+45)>5: cover=cover.cut(box(x,yB,25.5,1.8,8,6))
for x in [v*4.0 for v in range(-11,12)]:            # nose vents above the 45 mm slot line
    cover=cover.cut(box(x,-NOSE/2,39,1.8,8,8))   # SELV side only (SD-7)
for x in HX: cover=cover.cut(cyl(x,0,D-5,3.2,8))
cover=cover.cut(cyl(BTN,0,D-5,4.2,8)).cut(box(0,0,D-.4,W-8,NOSE-8,1).cut(box(0,0,D-2,200,200,1.2)))
def txt(s,x,y,z,size,d=.5): return cq.Workplane('XY').text(s,size,d+1,font='DejaVu Sans',kind='bold').translate((x,y,z-d))
for i,s in zip(USED,['L','N','C','1','2','3','4']): cover=cover.cut(txt(s,J1P[i],31.3,SH,3.4))
for p,s in zip(J2P+J3P,['A','B','G','1','2','3','4','P','G','G','+']): cover=cover.cut(txt(s,p,-32.6,SH,2.8))
cover=cover.cut(txt('SVC-100',-26,11.5,D-.4,6.5))
for x,s in zip(HX+[BTN],['PWR','NET','1','2','3','4','SET']): cover=cover.cut(txt(s,x,-6,D-.4,3.0))
btn=cyl(BTN,0,57.6,3.8,D+.3-57.6).union(cyl(BTN,0,57.6,6,1.2))
# ---- checks
def vol(a,b):
    try: return a.intersect(b).val().Volume()
    except Exception: return 0.0
solids=dict(base=base,cover=cover,foot=foot,button=btn); bad=[]; rep=[]
for n,q in solids.items(): print(n,'solids',q.solids().size(),'valid',q.val().isValid(),'vol cm3 %.1f'%(q.val().Volume()/1000))
for i,(x,y) in enumerate(HOLES): OPT['screw%d M3x14'%(i+1)]=cyl(x,y,3.0,3.0,14).union(cyl(x,y,.6,5.6,2.4))
OPT['antenna coax 1.37']=route([(16,-9,13.2+.6),(16,-9,19.5),(17,-27,20.5),(14,-34.5,22.5),(-18,-34.5,22.5),(-27,-31.5,21.5),(-33,-32.2,21),(-33,-33,21)],1.5)
OPT['SMA bulkhead']=cq.Workplane(obj=cq.Solid.makeCylinder(4.0,9.8,cq.Vector(-33,-33,21),cq.Vector(0,-1,0))).union(cq.Workplane(obj=cq.Solid.makeCylinder(3.175,12,cq.Vector(-33,-42,21),cq.Vector(0,-1,0)))).union(cq.Workplane(obj=cq.Solid.makeCylinder(5.0,2.2,cq.Vector(-33,-45.02,21),cq.Vector(0,-1,0))))
HJ=(-3.5,6.5); rb=lambda y0,z0,y1,z1:cq.Workplane('YZ').polyline([(y0-1.3,z0),(y0+1.3,z0),(y1+1.3,z1),(y1-1.3,z1)]).close().extrude(10,both=True)
# RD-28: J6 moved (EVT-R2). Plug body over J6 (JST PH 10-pin vertical: 22 x 4.5 mm footprint long axis follows the rotation),
# flat cable modelled as a 2.6 mm round bundle: up from the plug, across under the cover to the HMI header J7 (HJ).
_J6=PLACE['J6']; _jx,_jy,_ja=_J6[1],_J6[2],_J6[3]
_c=math.cos(math.radians(_ja)); _sn=math.sin(math.radians(_ja)); _cx,_cy=_jx+9.0*_c,_jy+9.0*_sn     # pin 1 origin -> connector centre
_plug=box(_cx,_cy,ZT+6.1,22 if abs(_c)>0.5 else 4.5,4.5 if abs(_c)>0.5 else 22,2.4)
OPT['HMI harness']=_plug.union(route([(_cx,_cy,ZT+8.5),(_cx,_cy,40.0),(HJ[0],HJ[1],42.0),(HJ[0],HJ[1],46.2)],2.6))
OPT['J7 header on HMI']=box(HJ[0],HJ[1],48.4,22,4.5,6.0)
OPT['plug USB-C overmold']=box(UX,-44.1-15,ZT+1.6-3.25,12.35,30,6.5)
OPT['plug RJ45 + boot']=box(38.2,-44.0-20,ZT+1.5,13.5,40,12.5)
for i in USED: OPT['wire J1.%d 2.5mm2'%(9-i)]=cq.Workplane(obj=cq.Solid.makeCylinder(1.8,25,cq.Vector(J1P[i],42.4,ZT+3.6),cq.Vector(0,1,0)))
for i,p in enumerate(J2P+J3P): OPT['wire SELV %d 1mm2'%(i+1)]=cq.Workplane(obj=cq.Solid.makeCylinder(1.25,25,cq.Vector(p,-42.1,ZT+4.2),cq.Vector(0,-1,0)))
for n,(x,y,z0,d,h) in {'screwdriver J1':(J1P[0],37.9,ZT+13.9,4.0,60),'screwdriver J3':(J3P[3],-37.5,ZT+9.3,3.0,60)}.items(): OPT[n]=cyl(x,y,z0,d,h)
LEDS=[cyl(x,0,56.0,2,1.1) for x in HX]
WX0,WX1=38.2-17.3/2,38.2+17.3/2; UXR=UX+13.9/2; zU=SPLIT-1+6.8
blank=cq.Workplane('XY').box(WX1-.3-(UXR+.35),2.0,15.8,centered=False).translate((UXR+.35,yB,ZT+.2)).union(cq.Workplane('XY').box(UXR+.35-(WX0+.3)+.01,2.0,ZT+16.0-(zU+.3),centered=False).translate((WX0+.3,yB,zU+.3)))
blank=blank.union(cq.Workplane('XY').box(WX1+1.5-(UXR+.35),1.2,17.5,centered=False).translate((UXR+.35,yB+T+.1,ZT+.2))).union(cq.Workplane('XY').box(UXR+.35-(WX0-1.3)+.01,1.2,ZT+17.7-(zU+.3),centered=False).translate((WX0-1.3,yB+T+.1,zU+.3)))
blank=blank.union(cq.Workplane('XY').box(14,10.9,3.0,centered=False).translate((31.2,yB+T+1.2,ZT+.05)))
for px in (33.76-1.275,33.76+10.155): blank=blank.union(cyl(px,-26.74-6.36,ZT-2.2,2.95,2.3))
OPT['WiFi blanking plug']=blank
b=parts['RV1'].val().BoundingBox(); g_,t_=.12,.43
shield=cq.Workplane('XY').box(b.xlen+g_+t_,b.ylen+2*(g_+t_),b.zlen+.2+t_,centered=False).translate((b.xmin-g_-t_,b.ymin-g_-t_,ZT+.3)).cut(cq.Workplane('XY').box(b.xlen+g_+5,b.ylen+2*g_,b.zlen+.2,centered=False).translate((b.xmin-g_,b.ymin-g_,ZT+.2)))
OPT['RV1 barrier Formex 0.43']=shield.cut(cq.Workplane('XY').box(20,1.2,40,centered=False).translate((PLACE['RV1'][1]+8.25,b.ymin-1.19,ZT)))   # RD-29: opening follows RV1 (R1.2: -16.1 with RV1 at -24.35)   # K1 is 0.45 mm from RV1: no wall there
bodies={**{k:(v,'part '+SRC[k]) for k,v in parts.items()},'pcb':(pcb,'pcb'),'hmi':(hmi,'pcb'),**{k:(v,'accessory') for k,v in OPT.items()}}
bb={k:v[0].val().BoundingBox() if len(v[0].vals())==1 else cq.Compound.makeCompound(v[0].vals()).BoundingBox() for k,v in bodies.items()}; bb['base']=base.val().BoundingBox(); bb['cover']=cover.val().BoundingBox()
sh=lambda w:w.val() if len(w.vals())==1 else cq.Compound.makeCompound(w.vals())
def hit(p,q):
    A,B=bb[p],bb[q]
    return not(A.xmax<=B.xmin or B.xmax<=A.xmin or A.ymax<=B.ymin or B.ymax<=A.ymin or A.zmax<=B.zmin or B.zmax<=A.zmin)
allow={('pcb',k) for k in parts}|{('WiFi blanking plug',k) for k in ('pcb','J4','plug RJ45 + boot')}|{('cover','screw%d M3x14'%i) for i in(1,2,3)}|{('antenna coax 1.37','SMA bulkhead'),('HMI harness','J6'),('HMI harness','J7 header on HMI'),('hmi','J7 header on HMI'),('J4','plug RJ45 + boot'),('J5','plug USB-C overmold')}
names=['base','cover']+list(bodies); get=lambda n:base if n=='base' else cover if n=='cover' else bodies[n][0]
for p,q in itertools.combinations(names,2):
    if not hit(p,q) or (p,q) in allow or (q,p) in allow or (p=='base' and q=='cover'): continue
    v=sum(x.Volume() for x in [sh(get(p)).intersect(sh(get(q)))]) if True else 0
    if v>.05: bad.append((p,q,round(v,2)))
for a_,b_ in (('base-cover',vol(base,cover)),('base-foot',vol(base,foot)),('cover-button',vol(cover,btn))):
    if b_>.05: bad.append((a_,round(b_,2)))
def gap(p,q): return sh(get(p)).distance(sh(get(q)))
rep=[('RV1 (TMOV max height) to cover',gap('RV1','cover')),('PS1 to cover',gap('PS1','cover')),('J1 to cover',gap('J1','cover')),('C1 to cover',gap('C1','cover')),('coax to cover',gap('antenna coax 1.37','cover')),('coax to HMI harness',gap('antenna coax 1.37','HMI harness')),('HMI harness to K4 (relay body)',gap('HMI harness','K4')),('HMI harness to K3',gap('HMI harness','K3')),('RV1 to K1 (RD-29)',gap('RV1','K1')),('RV1 to RV2 (RD-29)',gap('RV1','RV2')),('RJ45 boot to cover',gap('plug RJ45 + boot','cover')),('coax to PS1',gap('antenna coax 1.37','PS1')),('harness to cover',gap('HMI harness','cover')),('harness to K2',gap('HMI harness','K2')),('RV1 to J1',gap('RV1','J1')),('RV1 to F1',gap('RV1','F1')),('RV1 to PS1',gap('RV1','PS1')),('F2 to screw1',gap('F2','screw1 M3x14')),('F2 to RV5',gap('F2','RV5')),('PS1 pins to base floor',gap('PS1','base')),('J4 to cover window',gap('J4','cover')),('USB plug to cover',gap('plug USB-C overmold','cover')),('USB plug to base',gap('plug USB-C overmold','base'))]
MB=['J1','F1','F2','RV1','RV2','RV3','RV4','RV5']; MET=['screw1 M3x14','screw2 M3x14','screw3 M3x14','SMA bulkhead','antenna coax 1.37','HMI harness','J5','J6','BT1','hmi']
metal=[]
for m in MET:
    d,k=min((gap(k,m),k) for k in MB); metal.append((m,k,round(d,2)))
rep+=[('RV1 to J1 (after move)',gap('RV1','J1')),('RV1 to F1',gap('RV1','F1')),('RV1 barrier to PS1',gap('RV1 barrier Formex 0.43','PS1')),('RV1 barrier to J1',gap('RV1 barrier Formex 0.43','J1')),('RV1 barrier to F1',gap('RV1 barrier Formex 0.43','F1')),('RV1 barrier to cover',gap('RV1 barrier Formex 0.43','cover')),('blanking plug to cover (window fit)',gap('WiFi blanking plug','cover')),('blanking plug to USB plug',gap('WiFi blanking plug','plug USB-C overmold')),('blanking plug to J5',gap('WiFi blanking plug','J5')),('USB overmold to RJ45 boot',gap('plug USB-C overmold','plug RJ45 + boot')),('J4 to USB overmold',gap('J4','plug USB-C overmold')),('coax to PS1',gap('antenna coax 1.37','PS1')),('SMA to PS1',gap('SMA bulkhead','PS1')),('RV1 to K1',gap('RV1','K1')),('J3 to J5',gap('J3','J5')),('J2 to SMA',gap('J2','SMA bulkhead')),('J2 to PS1',gap('J2','PS1')),('U4 to J2',gap('U4','J2'))]
print('BOTTOM parts modelled:',sorted(BOTTOM)); print('INTERFERENCE:',bad or 'none'); print('mains bodies to metal/SELV accessories:',metal)
for n,g_ in rep: print('  gap %-32s %.2f mm'%(n,g_))
json.dump(dict(bottom=sorted(BOTTOM),interference=bad,gaps=rep,metal=metal,source=SRC,accessories=list(OPT)),open('interference.json','w'),indent=1)
ex.export(blank,'svc100_din_blank_rj45.step'); ex.export(blank,'svc100_din_blank_rj45.stl',tolerance=.05,angularTolerance=.2)
for n,s in (('base',base),('cover',cover)):
    b=s.val().BoundingBox(); print(n,'bbox %.1f x %.1f x %.1f z %.1f..%.1f'%(b.xlen,b.ylen,b.zlen,b.zmin,b.zmax))
for n,s in solids.items():
    ex.export(s,f'svc100_din_{n}.step'); ex.export(s,f'svc100_din_{n}.stl',tolerance=.05,angularTolerance=.2)
asm=cq.Assembly(name='SVC-100_DIN_R1')
grey=cq.Color(.9,.91,.92); 
asm.add(base,name='base',color=cq.Color(.25,.28,.31));asm.add(cover,name='cover',color=grey);asm.add(foot,name='foot',color=cq.Color(.95,.5,.1));asm.add(btn,name='button',color=cq.Color(.95,.5,.1))
asm.add(pcb,name='pcb',color=cq.Color(.05,.4,.25));asm.add(hmi,name='hmi',color=cq.Color(.05,.4,.25))
col=lambda k:cq.Color(.25,.6,.35) if k[:2] in('J1','J2','J3') else cq.Color(.75,.77,.8) if k[:2] in('J4','J5') else cq.Color(.2,.35,.75) if k[:2]=='RV' else cq.Color(.16,.16,.18)
for k,p in parts.items(): asm.add(cq.Workplane(obj=sh(p)),name=k,color=col(k))
for k in ('screw1 M3x14','screw2 M3x14','screw3 M3x14','antenna coax 1.37','SMA bulkhead','HMI harness','J7 header on HMI'): asm.add(cq.Workplane(obj=sh(OPT[k])),name=k.replace(' ','_').replace('.','p'),color=cq.Color(.8,.6,.2))
asm.export('svc100_din_assembly.step')
out=cq.Workplane('XY').rect(PCB_W,PCB_H).extrude(1)
for x,y in HOLES: out=out.cut(cyl(x,y,-1,3.4,4))
ex.export(out.section(),'svc100_din_pcb_outline.dxf')
json.dump(dict(pcb=[PCB_W,PCB_H],holes=HOLES,place={k:list(v) for k,v in PLACE.items()},sma=SMA,hmi=dict(size=[87,24],center=[-3.5,0],leds=HX,button=BTN,holes=HB)),open('placement.json','w'),indent=1)
os.makedirs('/tmp/s12evt',exist_ok=True)
for k,p in list(parts.items())+[('pcb',pcb),('hmi',hmi)]+[(k,v) for k,v in OPT.items() if not k.startswith('screwdriver')]: ex.export(cq.Workplane(obj=sh(p)),'/tmp/s12evt/%s.stl'%k.replace(' ','_'),tolerance=.1)
