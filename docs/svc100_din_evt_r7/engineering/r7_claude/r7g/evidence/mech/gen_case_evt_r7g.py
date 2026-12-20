#!/usr/bin/env python3
"""SVC-100 DIN EVT-R7G (RD-184: USB-C window +0.25 mm per side; positions = R7E/R7G board, RV1 envelope 17x11x22 max). Was: SVC-100 DIN EVT-R7E (RD-167: T2 rebuilt from the R7E PCBs - J9 Amphenol 20021511-00016T4LF at KiCad (146.6,92.4), adapter J1 same part on the B side, board cut to y119.2; socket retention; RD-169 FPC cable clips). Was: EVT-R7D (RD-160 LAN variants T0-T3, RD-162 antenna variants SMA/PIGTAIL/FPC, RD-163 validation). Was: EVT-R7C (reviewer corrections C1/C2: antenna re-route away from PS1/K4, insulated feedthrough + strain relief, worst-case tolerance). Based on EVT-R6 (RD-55 concept B2: H3 moved, HMI shortened, nose WIZ850io, harness re-routed). Derived from the EVT-R2 layout check (RD-28 J6 + harness, RD-29 RV1 + barrier opening) (R1.2 enclosure unchanged, part positions from the EVT KiCad board). R1.2 enclosure, 6 modules, DIN 43880-style profile. Units mm.  pip install cadquery ; python3 gen_case.py
X = width, +Y = top (mains side), Z = out of the rail. Z=0 is the face that sits on the rail."""
import cadquery as cq, itertools, json, sys, glob, os, math
MODELS=sys.argv[1] if len(sys.argv)>1 else '/mnt/user-data/uploads/3dmodels'
from cadquery import exporters as ex
W,H=105.0,90.0; T=2.0; FL=2.5               # outer size, wall, floor
PCB_W,PCB_H,PCB_T=100.0,85.0,1.6; ZB=7.5; ZT=ZB+PCB_T
SPLIT=ZT; SH=35.0; D=62.0; NOSE=44.6         # split plane, shoulder height, total depth, nose height (45 mm slot)
HOLES=[(46,38.3),(-45,-36),(46.0,-38.5)]   # R6 RD-55: H3 moved from (45.5,-2) out of the nose
CL=0.25
def box(x,y,z0,dx,dy,dz): return cq.Workplane('XY').box(dx,dy,dz,centered=(True,True,False)).translate((x,y,z0))
def bx(x0,x1,y0,y1,z0,z1): return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
def cyl(x,y,z0,d,h): return cq.Workplane('XY').circle(d/2).extrude(h).translate((x,y,z0))
# ---- components: KiCad STEP where the library has one ('STEP'), else solid built from manufacturer drawing ('DIM')
J1P=[-43.6+5.08*i for i in range(9)]; USED=[0,2,4,5,6,7,8]   # left->right L - N - COM 1 2 3 4 = pads 9..1
J2P=[-22.5+3.5*i for i in range(3)]; J3P=[-10.25+3.5*i for i in range(8)]   # R1.2: 2 mm left, 1.75 mm wall to the USB window
PLACE={ # ref:(footprint, origin x, origin y, rotation ccw) board coordinates, Y up
'J1':('TerminalBlock_Phoenix_MKDS-1,5-9-5.08_1x09_P5.08mm_Horizontal',-2.96,37.7,180),'F1':('Fuse_Schurter_UMT-H_5.3x16.0mm',-39.3,27.2,0),'F2':('Fuse_Schurter_UMT-H_5.3x16.0mm',31.8,27.2,0),
'RV1':('RV_Disc_D15.5mm_W11mm_P7.5mm',-24.35,29.15,0),'PS1':('Converter_ACDC_MeanWell_IRM-10-xx_THT',-32.8,15.35,-90),
**{'K%d'%(i+1):('Relay_SPST_Omron_G5NB',-14.35+10*i,.45,90) for i in range(4)},
'J2':('TerminalBlock_Phoenix_PT-1,5-3-3.5-H_1x03_P3.50mm_Horizontal',J2P[0],-37.5,0),'J3':('TerminalBlock_Phoenix_PT-1,5-8-3.5-H_1x08_P3.50mm_Horizontal',J3P[0],-37.5,0),
'J5':('USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal',23.5,-39.8,0),'J6':('JST_PH_B10B-PH-K_1x10_P2.00mm_Vertical',-7,-29.7,0),
'U2':('ESP32-WROOM-32UE',10,-16.8,0),'U3':('SOIC-16_3.9x9.9mm_P1.27mm',-5,-15.2,0),'U4':('SOIC-8_3.9x4.9mm_P1.27mm',-17,-28,0),'U8':('SOT-23-6',24.3,-32.6,0),
**{'U%d'%(11+i):('SMDIP-4_W7.62mm',25,-9.5-5.9*i,0) for i in range(4)},'C1':('CP_Elec_8x10.5',-14.6,-9.5,0),'C8':('CP_Elec_6.3x5.8',-5.5,-5.9,90),'BT1':('BatteryHolder_Keystone_3000_1x12mm',39.2,8.5,0),'J9':('Header_2x08_P1.27mm_Shrouded_Vertical_Amphenol_20021511-00016T4LF',46.6,-9.9,0)}
# ---- EVT: take part origins from the EVT KiCad placement (KiCad X,Y,rot,bottom -> board x=X-100, y=82.5-Y)
import json as _j
_E=_j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'positions_r7e.json')))
BOTTOM=set()
for _r in list(PLACE):
    if _r in _E:
        _X,_Y,_a,_b=_E[_r]; PLACE[_r]=(PLACE[_r][0],round(_X-100,3),round(82.5-_Y,3),_a)
        if _b: BOTTOM.add(_r)
DIM={ # local solid in footprint coords with Y up, z from PCB top
'Fuse_Schurter_UMT-H_5.3x16.0mm':[(0,0,0,15.4,5.35,5.35)],'RV_Disc_D15.5mm_W11mm_P7.5mm':[(3.75,-3.35,0,17.0,11.0,22.0)],
'Converter_ACDC_MeanWell_IRM-10-xx_THT':[(19.25,-1.5,0,45.7,25.4,21.5)]+[(x,y,-4.5,1,1,4.6) for x,y in ((0,0),(0,-10.75),(38.5,-10.75),(38.5,-2.75))],
'RJ45_Hanrun_HR911105A_Horizontal':[(4.44,-6.61,0,16.04,21.3,13.5)],'ESP32-WROOM-32UE':[(0,0,0,18,19.2,3.2)],'IDC-Header_2x08_P2.54mm_Vertical':[(1.27,-8.89,0,8.75,27.98,9.0)],'Header_2x08_P1.27mm_Shrouded_Vertical_Amphenol_20021511-00016T4LF':[(0.635,-4.445,0,5.1,16.46,5.4)]}   # Wurth 61201621621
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
LANV=os.environ.get('LANV','T2'); ANTV=os.environ.get('ANTV','FPC'); TAG='r7g_%s_%s'%(LANV,ANTV)
SMA=(31.0,26.0); OPT={}   # R7C C1: SMA moved from (-33,21) [2.0 mm to PS1] to the SELV corner right of J5, above the USB window
# cables, screws, mating plugs (checked separately)
pcb=box(0,0,ZB,PCB_W,PCB_H,PCB_T)
for x,y in HOLES: pcb=pcb.cut(cyl(x,y,ZB-1,3.4,4))
HMI_R=33.1   # R6: right edge 40.0 -> 33.1 (6.9 mm cut, tolerance stack)
hmi=box((-47+HMI_R)/2,0,54.4,HMI_R+47,24,1.6); HX=[-36,-24,-6,2,10,18]; BTN=30.0
HB=[(-44,9),(29.0,9),(-44,-9),(29.0,-9)]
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
# R7C C2: 0.4 mm relief pocket in the +Y wall in front of the J1 body (worst case 0.0 mm before; wall 2.0 -> 1.6 mm locally)
J1RX=(-47.0,1.2)
cover=cover.cut(bx(J1RX[0],J1RX[1],H/2-T-0.01,H/2-T+0.4,SPLIT-0.5,23.8)); base=base.cut(bx(J1RX[0],J1RX[1],H/2-T-0.01,H/2-T+0.4,FL+0.5,SPLIT+0.01))
for i in USED: cover=cover.cut(win(J1P[i],yT,SPLIT-1,3.8,7.5)).cut(cyl(J1P[i],37.9,SH-5,4.2,10))
for p in J2P+J3P: cover=cover.cut(win(p,yB,SPLIT-1,2.7,6.8)).cut(cyl(p,-37.5,SH-5,3.1,10))
UX=23.5; cover=cover.cut(win(UX,yB,SPLIT-1,14.4,7.3)); base=base.cut(box(UX,yB,ZB-.8,14.4,5.2,10))   # R7G RD-184: +0.25 mm per side (worst-case overmold clearance was 0.07 mm)
if ANTV=='SMA': cover=cover.cut(cq.Workplane('XZ').circle(3.25).extrude(8,both=True).translate((SMA[0],yB,SMA[1])))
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

# ---- R6 RD-55/57: nose-mounted WIZ850io on the LAN adapter (concept B2). Datum = cover (side wall + front wall).
INW=W/2-T; G_RJ=1.0                                    # RJ45 to inner side wall, nominal (tolerance stack in TOLERANCE-STACK-R6.md)
RJ_X1=INW-G_RJ; RJ_X0=RJ_X1-13.61; MP_X1=RJ_X0; MP_X0=MP_X1-1.6; SP_X0=MP_X0-2.54
SOCK_H=8.5; AD_X1=SP_X0-SOCK_H; AD_X0=AD_X1-1.6
FRONT=D-T-0.2; MZ1=FRONT-1.0; MZ0=FRONT-25.75; PIN1_Z=FRONT-9.10; PZ=[PIN1_Z-2.54*i for i in range(6)]   # RJ45 face 0.2 mm behind the cover inner face
ROW=(-10.16,10.16); AZ1=PIN1_Z+2.5; AZ0=AZ1-27.8; BZ0=AZ1-17.08+0.5   # adapter 32 x 27.8 (KiCad R6)
def bx(x0,x1,y0,y1,z0,z1): return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
lan_mod=bx(MP_X0,MP_X1,-11.5,11.5,MZ0,MZ1).union(bx(RJ_X0,RJ_X1,-8.05,8.05,FRONT-21.0,FRONT))
for y in ROW: lan_mod=lan_mod.union(bx(SP_X0,MP_X0,y-1.27,y+1.27,PZ[-1]-1.27,PZ[0]+1.27))
lan_adp=bx(AD_X0,AD_X1,-16,16,AZ0,AZ1)
for y in ROW: lan_adp=lan_adp.union(bx(AD_X1,SP_X0,y-1.27,y+1.27,PZ[-1]-1.27,PZ[0]+1.27))
KEY_Z=PZ[-1]-6.15   # RD-57 keying bar centre: 4.55..7.75 mm beyond pin 6 (module PCB ends 3.95 mm, reversed module 8.35 mm)
lan_j1=bx(AD_X0-9.0,AD_X0,-13.9,15.1,AZ1-27.48,AZ1-17.58)   # Wurth 61201621621 on the adapter B side (R6)
lan_br=bx(AD_X0-2.0,AD_X0,-16,16,BZ0,AZ1-1.0).union(bx(AD_X0-2.0,INW,-16,-13,BZ0,BZ0+3)).union(bx(AD_X0-2.0,INW,13,16,BZ0,BZ0+3))
lan_br=lan_br.union(bx(MP_X0-0.5,MP_X1+0.5,-16,16,KEY_Z-0.8,KEY_Z+0.8)).union(bx(MP_X0-0.5,MP_X1+0.5,-16,-13,KEY_Z-0.8,BZ0+3)).union(bx(MP_X0-0.5,MP_X1+0.5,13,16,KEY_Z-0.8,BZ0+3))   # RD-57 keying bar + legs to the arms: blocks a 180-degree reversed module
OPEN=(RJ_X0-0.9,RJ_X1+0.9,-8.95,8.95)   # R7C C2: 0.6 -> 0.9 mm per side (module on printed bracket: worst case 0.13 mm at 0.6)
cover=cover.cut(bx(OPEN[0],OPEN[1],OPEN[2],OPEN[3],D-T-1.0,D+1.0))
lan_blank=bx(OPEN[0]+0.1,OPEN[1]-0.1,OPEN[2]+0.1,OPEN[3]-0.1,D-T,D).union(bx(OPEN[0]-1.5,OPEN[1]+1.5,OPEN[2]-1.5,OPEN[3]+1.5,D-T-1.2,D-T))
OPT['LAN WIZ850io']=lan_mod; OPT['LAN adapter']=lan_adp; OPT['LAN adapter J1']=lan_j1; OPT['LAN bracket']=lan_br
OPT['LAN RJ45 plug']=bx(RJ_X0+0.2,RJ_X1-0.2,-6.9,6.9,FRONT-8,FRONT+30)
_J9=PLACE['J9']; _j9x,_j9y=_J9[1],_J9[2]
OPT['J9 IDC socket']=bx(_j9x-3.0,_j9x+5.5,_j9y-23.0,_j9y+5.3,ZT+9.0,ZT+14.5)
OPT['J1 IDC socket']=bx(AD_X0-14.5,AD_X0-9.0,-14.4,15.6,AZ1-27.98,AZ1-17.08)
RIB=[(AD_X0-15.0,0.6,AZ1-22.5),(AD_X0-17.0,-24.0,27.5),(_j9x-2.0,-24.0,27.5),(_j9x+1.27,_j9y-8.9,ZT+15.5)]
OPT['LAN ribbon']=route(RIB,1.6)
RIB_LEN=sum(math.dist(a,b) for a,b in zip(RIB,RIB[1:]))
# ---- checks
def vol(a,b):
    try: return a.intersect(b).val().Volume()
    except Exception: return 0.0
solids=dict(base=base,cover=cover,foot=foot,button=btn); bad=[]; rep=[]
for n,q in solids.items(): print(n,'solids',q.solids().size(),'valid',q.val().isValid(),'vol cm3 %.1f'%(q.val().Volume()/1000))
for i,(x,y) in enumerate(HOLES): OPT['screw%d M3x14'%(i+1)]=cyl(x,y,3.0,3.0,14).union(cyl(x,y,.6,5.6,2.4))
# R7C C1: U.FL plug exits horizontally towards -Y (away from K4 coil end), runs over U2, turns +X below Y=-29 (clear of J6/HMI harness),
# then up to the SMA rear. Coax 1.37 mm + 0.3 mm PO heat-shrink over the whole internal length, modelled as a 2.0 mm bundle.
SX,SZ=SMA; SY0=-43.0                       # inner face of the -Y wall
COAX=[(16,-9,13.8),(16,-15,13.8),(16,-24,15.0),(17,-30,19.0),(22,-32.5,23.5),(27,-33.6,26.0),(SX,-33.6,SZ)]
OPT['antenna coax 1.37']=route(COAX,2.0)
COAX_LEN=sum(math.dist(a,b) for a,b in zip(COAX,COAX[1:]))
SMA_Y0=SY0+9.8                              # rear end of the panel jack body (9.8 mm behind the wall)
OPT['SMA bulkhead']=cq.Workplane(obj=cq.Solid.makeCylinder(4.0,9.8,cq.Vector(SX,SMA_Y0,SZ),cq.Vector(0,-1,0))).union(cq.Workplane(obj=cq.Solid.makeCylinder(3.175,12,cq.Vector(SX,SY0+1,SZ),cq.Vector(0,-1,0)))).union(cq.Workplane(obj=cq.Solid.makeCylinder(5.0,2.2,cq.Vector(SX,-45.02,SZ),cq.Vector(0,-1,0))))
# insulated feedthrough: PA66 V-0 boot over the jack rear body and the coax exit (1.2 mm wall), seated against the wall boss
_boot=cq.Workplane(obj=cq.Solid.makeCylinder(5.25,11.2,cq.Vector(SX,SY0+11.2,SZ),cq.Vector(0,-1,0))).cut(cq.Workplane(obj=cq.Solid.makeCylinder(4.05,12,cq.Vector(SX,SY0+11.5,SZ),cq.Vector(0,-1,0))))
OPT['SMA insulating boot']=_boot.cut(cq.Workplane(obj=cq.Solid.makeCylinder(1.05,3,cq.Vector(SX,SY0+12,SZ),cq.Vector(0,-1,0))))
# strain relief: moulded clip on the cover (X-wall rib) 4 mm in front of the boot; coax pinched in a 1.9 mm slot
_cx,_cy,_cz=23.0,-32.72,24.0                # on the (22,-32.5,23.5)->(27,-33.6,26) segment, 2.4 mm in front of the boot (x>=25.75)
clip=box(_cx,_cy,_cz-3.5,2.0,5.0,7.0).union(box(_cx,(_cy+SY0)/2,_cz-3.5,2.0,abs(SY0-_cy)+0.6,2.0))   # post + rib to the -Y wall
clip=clip.cut(cq.Workplane(obj=cq.Solid.makeCylinder(0.95,4,cq.Vector(_cx-2,_cy,_cz),cq.Vector(1,0,0))))
OPT['coax clip (cover)']=clip
HJ=(-3.5,6.5); rb=lambda y0,z0,y1,z1:cq.Workplane('YZ').polyline([(y0-1.3,z0),(y0+1.3,z0),(y1+1.3,z1),(y1-1.3,z1)]).close().extrude(10,both=True)
# RD-28: J6 moved (EVT-R2). Plug body over J6 (JST PH 10-pin vertical: 22 x 4.5 mm footprint long axis follows the rotation),
# flat cable modelled as a 2.6 mm round bundle: up from the plug, across under the cover to the HMI header J7 (HJ).
_J6=PLACE['J6']; _jx,_jy,_ja=_J6[1],_J6[2],_J6[3]
_c=math.cos(math.radians(_ja)); _sn=math.sin(math.radians(_ja)); _cx,_cy=_jx+9.0*_c,_jy+9.0*_sn     # pin 1 origin -> connector centre
_plug=box(_cx,_cy,ZT+6.1,22 if abs(_c)>0.5 else 4.5,4.5 if abs(_c)>0.5 else 22,2.4)
OPT['HMI harness']=_plug.union(route([(_cx,_cy,ZT+8.5),(_cx,-18.6,ZT+11.0),(_cx,-18.6,40.0),(10.0,-18.6,40.0),(HJ[0],HJ[1],42.0),(HJ[0],HJ[1],46.2)],2.6))   # R6 re-route: outside the LAN stack (y < -17.6)
OPT['J7 header on HMI']=box(HJ[0],HJ[1],48.4,22,4.5,6.0)
OPT['plug USB-C overmold']=box(UX,-44.1-15,ZT+1.6-3.25,12.35,30,6.5)
for i in USED: OPT['wire J1.%d 2.5mm2'%(9-i)]=cq.Workplane(obj=cq.Solid.makeCylinder(1.8,25,cq.Vector(J1P[i],42.4,ZT+3.6),cq.Vector(0,1,0)))
for i,p in enumerate(J2P+J3P): OPT['wire SELV %d 1mm2'%(i+1)]=cq.Workplane(obj=cq.Solid.makeCylinder(1.25,25,cq.Vector(p,-42.1,ZT+4.2),cq.Vector(0,-1,0)))
for n,(x,y,z0,d,h) in {'screwdriver J1':(J1P[0],37.9,ZT+13.9,4.0,60),'screwdriver J3':(J3P[3],-37.5,ZT+9.3,3.0,60)}.items(): OPT[n]=cyl(x,y,z0,d,h)
LEDS=[cyl(x,0,56.0,2,1.1) for x in HX]
b=parts['RV1'].val().BoundingBox(); g_,t_=.12,.43
shield=cq.Workplane('XY').box(b.xlen+g_+t_,b.ylen+2*(g_+t_),b.zlen+.2+t_,centered=False).translate((b.xmin-g_-t_,b.ymin-g_-t_,ZT+.3)).cut(cq.Workplane('XY').box(b.xlen+g_+5,b.ylen+2*g_,b.zlen+.2,centered=False).translate((b.xmin-g_,b.ymin-g_,ZT+.2)))
OPT['RV1 barrier Formex 0.43']=shield.cut(cq.Workplane('XY').box(20,1.2,40,centered=False).translate((PLACE['RV1'][1]+8.25,b.ymin-1.19,ZT)))   # RD-29: opening follows RV1 (R1.2: -16.1 with RV1 at -24.35)   # K1 is 0.45 mm from RV1: no wall there

# ======================= R7D variants =======================
# ---- RD-160 LAN stack: T0 = R7C as is; T1 = maximum raise with the 2.54 mm 2x8 box header; T2 = adapter raised to z 34.0 with a
#      1.27 mm 2x8 shrouded header between the module socket columns (needs J9 + cable change); T3 = LAN stack removed (separate LAN module)
LANINFO={}
def socket_blocks():
    w=None
    for y in ROW:
        q=bx(AD_X1,SP_X0,y-1.27,y+1.27,PZ[-1]-1.27,PZ[0]+1.27); w=q if w is None else w.union(q)
    return w
if LANV=='T1':
    R1=PZ[-1]-1.27-0.73; R2=R1-2.54; HC=(R1+R2)/2; ABOT=R2-1.6        # header rows 2.0 mm (pad edge 0.3 mm) below the lowest socket pin
    OPT['LAN adapter']=bx(AD_X0,AD_X1,-16,16,ABOT,AZ1).union(socket_blocks())
    OPT['LAN adapter J1']=bx(AD_X0-9.0,AD_X0,-14.59,13.39,HC-4.375,HC+4.375)
    OPT['J1 IDC socket']=bx(AD_X0-14.5,AD_X0-9.0,-15.1,14.9,HC-5.45,HC+5.45)
    BZN=HC+4.375+0.5
    br=bx(AD_X0-2.0,AD_X0,-16,16,BZN,AZ1-1.0).union(bx(AD_X0-2.0,INW,-16,-13,BZN,BZN+3)).union(bx(AD_X0-2.0,INW,13,16,BZN,BZN+3))
    br=br.union(bx(MP_X0-0.5,MP_X1+0.5,-16,16,KEY_Z-0.8,KEY_Z+0.8)).union(bx(MP_X0-0.5,MP_X1+0.5,-16,-13,KEY_Z-0.8,BZN+3)).union(bx(MP_X0-0.5,MP_X1+0.5,13,16,KEY_Z-0.8,BZN+3))
    OPT['LAN bracket']=br
    RIB=[(AD_X0-15.0,-0.6,HC),(AD_X0-17.0,-24.0,HC-4),(_j9x-2.0,-24.0,28.0),(_j9x+1.27,_j9y-8.9,ZT+15.5)]; OPT['LAN ribbon']=route(RIB,1.6)
    LANINFO=dict(adapter_bottom=ABOT,header_rows=[R1,R2],raise_mm=ABOT-AZ0)
elif LANV=='T2':
    # R7E: geometry from the saved KiCad files (adapter svc100_lan_adapter.kicad_pcb, main svc100_din_main_evt.kicad_pcb)
    # adapter board -> mech: y = X_adapter - 115.4 (J2/J3 socket columns at -/+10.16), z = PIN1_Z - (Y_adapter - 103.0)
    AZ=lambda Y: PIN1_Z-(Y-103.0)
    ABOT=AZ(119.2); ATOP=AZ(100.0); R1=AZ(115.565); R2=AZ(116.835); HC=(R1+R2)/2; YC=0.0
    BODY_Z=(AZ(118.75),AZ(113.65)); HH=5.4                     # Minitek127 shroud 16.46 x 5.1 x 5.4 mm, B side (towards -x)
    OPT['LAN adapter']=bx(AD_X0,AD_X1,-15.4,16.6,ABOT,ATOP).union(socket_blocks())
    OPT['LAN adapter J1']=bx(AD_X0-HH,AD_X0,YC-8.23,YC+8.23,BODY_Z[0],BODY_Z[1])
    SK=5.0                                                     # mated IDC socket + strain relief above the shroud (envelope, P/N to confirm)
    OPT['J1 IDC socket']=bx(AD_X0-HH-SK,AD_X0-HH,YC-8.5,YC+8.5,HC-2.75,HC+2.75)
    br=OPT['LAN bracket'].cut(bx(AD_X0-2.6,AD_X0+0.1,YC-9.03,YC+9.03,BODY_Z[0]-0.8,BODY_Z[1]+0.8))   # window for the shroud (0.6 mm per side)
    XB=AD_X0-HH-SK-0.5                                         # retention: two bars 0.3 mm behind the socket back, ribbon passes between them (|y|<6)
    for sgn in (-1,1):
        br=br.union(bx(XB-1.0,AD_X0-2.0,*sorted((sgn*9.0,sgn*10.0)),HC-2.6,HC+2.6))          # side post from the bracket plate
        br=br.union(bx(XB-1.0,XB,*sorted((sgn*6.0,sgn*10.0)),HC-2.6,HC+2.6))                # retaining bar
    OPT['LAN bracket']=br
    JX,JY=PLACE['J9'][1]+0.635,PLACE['J9'][2]-4.445          # shroud centre on the main PCB
    OPT['J9 IDC socket']=bx(JX-2.75,JX+2.75,JY-8.5,JY+8.5,ZT+HH,ZT+HH+SK)
    HD=bx(JX+1.3,INW+0.01,JY-8.0,JY+8.0,ZT+HH+SK+0.8,ZT+HH+SK+2.3)   # J9 hold-down ledge from the cover side wall (ribbon at |x-JX|<0.6 stays free)
    OPT['J9 hold-down (cover)']=HD
    J9RELIEF=(JY-10.5,JY+10.5,ZT+1.0,ZT+HH+SK+0.8)   # 0.5 mm relief pocket in the +x side wall beside the mated J9 socket (wall 2.0 -> 1.5 mm locally)
    cover=cover.cut(bx(INW-0.01,INW+0.5,*J9RELIEF))
    RIB=[(XB-0.5,YC,HC),(8.0,-9.0,36.5),(8.0,-13.0,32.0),(25.0,-13.5,29.0),(JX,JY,27.0),(JX,JY,ZT+HH+SK)]; OPT['LAN ribbon']=route(RIB,1.2)   # R7E: route kept >= 9.6 mm lateral from the K3/K4 cases
    LANINFO=dict(adapter_bottom=round(ABOT,2),adapter_top=round(ATOP,2),header_rows_z=[round(R1,3),round(R2,3)],header_centre_z=round(HC,3),raise_mm=round(ABOT-AZ0,2),
                 j9_shroud_centre=[JX,JY],j9='Amphenol 20021511-00016T4LF (R7E main PCB)',retention='adapter: bracket bars 0.3 mm behind socket; J9: cover ledge 0.5 mm above socket')
elif LANV=='T3':
    for k in ('LAN WIZ850io','LAN adapter','LAN adapter J1','LAN bracket','LAN RJ45 plug','LAN ribbon','J1 IDC socket','J9 IDC socket'): OPT.pop(k,None)
    OPT['LAN blank insert']=lan_blank
    LANINFO=dict(note='LAN stack removed; Wi-Fi variant with blank insert; Ethernet moved to a separate module')
if LANV!='T0': RIB_LEN=sum(math.dist(a,b) for a,b in zip(RIB,RIB[1:])) if LANV in ('T1','T2') else 0
# ---- RD-162 antenna: SMA = R7C jack + boot + clip; PIGTAIL = IPEX whip (Espressif-type 100 mm) through a grommet in the nose face;
#      FPC = Molex 146153-0100 (34.9 x 9 x 0.1 mm, 100 mm U.FL cable) bonded under the nose front face. No external metal in PIGTAIL/FPC.
if ANTV in ('PIGTAIL','FPC'):
    for k in ('antenna coax 1.37','SMA bulkhead','SMA insulating boot','coax clip (cover)'): OPT.pop(k,None)
    FX,FY=-26.5,-15.5
    COAX=[(16,-9,13.8),(16,-15,13.8),(14,-21,20.0),(8,-18.4,32.5),(2,-17.8,40.0),(-5,-17.0,50.0),(-12,-16.5,56.6),(FX,FY,58.0)]
    if ANTV=='FPC':
        OPT['FPC antenna 146153']=bx(FX-17.45,FX+17.45,FY-4.5,FY+4.5,D-T-0.3,D-T)
        OPT['antenna cable 1.13']=route(COAX,1.6)
        cover=cover.union(bx(FX-18.5,FX+18.5,FY-5.5,FY-4.6,D-T-1.2,D-T+0.01)).union(bx(FX-18.5,FX+18.5,FY+4.6,FY+5.5,D-T-1.2,D-T+0.01))   # locating ribs
    else:
        COAX=COAX[:-1]+[(FX,FY,57.5),(FX,FY,63.0)]
        OPT['antenna cable 1.13']=route(COAX,1.6)
        cover=cover.cut(cyl(FX,FY,D-T-1,6.2,4))
        OPT['grommet (TPE)']=cyl(FX,FY,D-T-0.8,6.0,3.8).cut(cyl(FX,FY,D-T-1,1.7,5))
        OPT['whip (external)']=cq.Workplane(obj=cq.Solid.makeCylinder(2.5,100,cq.Vector(FX,FY,D+3.0),cq.Vector(1,0,0))).union(cyl(FX,FY,D,5.0,3.0))
    if ANTV=='FPC':
        WY=-NOSE/2+T
        for i,(a_,b_) in enumerate(((COAX[3],COAX[4]),(COAX[4],COAX[5]),(COAX[5],COAX[6]))[1:],1):
            m_=tuple((p+q)/2 for p,q in zip(a_,b_)); d_=[q-p for p,q in zip(a_,b_)]; n_=math.sqrt(sum(v*v for v in d_)); u_=[v/n_ for v in d_]
            p0=tuple(m_[k]-8*u_[k] for k in range(3)); p1=tuple(m_[k]+8*u_[k] for k in range(3))
            clip=bx(m_[0]-2.2,m_[0]+2.2,WY-0.01,m_[1]+1.6,m_[2]-2.2,m_[2]+2.2).cut(bar(p0,p1,1.8))
            for off in (0.6,1.2,1.8): clip=clip.cut(bar(tuple(p0[k]+(off if k==1 else 0) for k in range(3)),tuple(p1[k]+(off if k==1 else 0) for k in range(3)),0.9))
            OPT['cable clip %d (cover)'%i]=clip
    COAX_LEN=sum(math.dist(a,b) for a,b in zip(COAX,COAX[1:]))
CABLE={'SMA':'antenna coax 1.37','FPC':'antenna cable 1.13','PIGTAIL':'antenna cable 1.13'}[ANTV]

bodies={**{k:(v,'part '+SRC[k]) for k,v in parts.items()},'pcb':(pcb,'pcb'),'hmi':(hmi,'pcb'),**{k:(v,'accessory') for k,v in OPT.items()}}
bb={k:v[0].val().BoundingBox() if len(v[0].vals())==1 else cq.Compound.makeCompound(v[0].vals()).BoundingBox() for k,v in bodies.items()}; bb['base']=base.val().BoundingBox(); bb['cover']=cover.val().BoundingBox()
sh=lambda w:w.val() if len(w.vals())==1 else cq.Compound.makeCompound(w.vals())
def hit(p,q):
    A,B=bb[p],bb[q]
    return not(A.xmax<=B.xmin or B.xmax<=A.xmin or A.ymax<=B.ymin or B.ymax<=A.ymin or A.zmax<=B.zmin or B.zmax<=A.zmin)
allow={('pcb',k) for k in parts}|{('LAN WIZ850io','LAN adapter'),('LAN adapter','LAN adapter J1'),('LAN adapter','LAN bracket'),('LAN WIZ850io','LAN RJ45 plug'),('J9','J9 IDC socket'),('LAN ribbon','J9 IDC socket'),('LAN ribbon','J1 IDC socket'),('LAN adapter J1','J1 IDC socket'),('LAN adapter','LAN adapter J1')}|{('cover','screw%d M3x14'%i) for i in(1,2,3)}|{('antenna coax 1.37','SMA bulkhead'),('antenna coax 1.37','SMA insulating boot'),('SMA bulkhead','SMA insulating boot'),('antenna coax 1.37','coax clip (cover)'),('coax clip (cover)','cover'),('SMA insulating boot','cover'),('SMA bulkhead','cover'),('HMI harness','J6'),('HMI harness','J7 header on HMI'),('hmi','J7 header on HMI'),('J5','plug USB-C overmold')}
names=['base','cover']+list(bodies); get=lambda n:base if n=='base' else cover if n=='cover' else bodies[n][0]
def gap(p,q): return sh(get(p)).distance(sh(get(q)))

# ======================= R7D evaluation =======================
allow|={('antenna cable 1.13','cable clip 1 (cover)'),('antenna cable 1.13','cable clip 2 (cover)'),('cable clip 1 (cover)','cover'),('cable clip 2 (cover)','cover'),('J9 hold-down (cover)','cover'),('antenna cable 1.13','FPC antenna 146153'),('antenna cable 1.13','grommet (TPE)'),('antenna cable 1.13','whip (external)'),('grommet (TPE)','cover'),('whip (external)','grommet (TPE)'),('FPC antenna 146153','cover'),('LAN blank insert','cover'),('J9','J9 IDC socket'),('LAN adapter J1','LAN bracket')}
names=['base','cover']+list(bodies); bad=[]
for p,q in itertools.combinations(names,2):
    if not hit(p,q) or (p,q) in allow or (q,p) in allow or (p=='base' and q=='cover'): continue
    if p.startswith('screwdriver') or q.startswith('screwdriver') or p.startswith('wire ') or q.startswith('wire '): continue
    v=sh(get(p)).intersect(sh(get(q))).Volume()
    if v>.05: bad.append((p,q,round(v,2)))
for a_,b_ in (('base-cover',vol(base,cover)),('base-foot',vol(base,foot)),('cover-button',vol(cover,btn))):
    if b_>.05: bad.append((a_,round(b_,2)))
print('VARIANT',TAG,'INTERFERENCE:',bad or 'none')
_g=lambda w:sh(w)
def dist(a,b): return _g(a).distance(_g(b))
MB=['J1','F1','F2','RV1','PS1','K1','K2','K3','K4']
# live model (same as R7C): MAINS pads as pin/solder-joint cylinders + the live end of housings whose internal metal is not drawn
MAINS_PADS={'J1':[(J1P[i],37.7) for i in USED],'PS1':[(-32.8,13.35),(-43.55,13.35)],**{'K%d'%(i+1):[(-9.65+10*i,9.20),(-9.65+10*i,16.20)] for i in range(4)}}
for r in ('F1','F2','RV1'):
    b_=bb[r]; MAINS_PADS[r]=[(b_.xmin+.5,(b_.ymin+b_.ymax)/2),(b_.xmax-.5,(b_.ymin+b_.ymax)/2)]
live=None
for r,pts in MAINS_PADS.items():
    for x,y in pts:
        c=cyl(x,y,ZB-1.8,2.2,PCB_T+3.3); live=c if live is None else live.union(c)
HALF={}
for i in range(4):
    b_=bb['K%d'%(i+1)]; HALF['K%d contact half'%(i+1)]=bx(b_.xmin,b_.xmax,(b_.ymin+b_.ymax)/2,b_.ymax,ZT,b_.zmax)
b_=bb['PS1']; HALF['PS1 input half']=bx(b_.xmin,b_.xmax,(b_.ymin+b_.ymax)/2,b_.ymax,ZT,b_.zmax)
for r in ('J1','F1','F2','RV1'): HALF[r+' body']=parts[r]
# off-board SELV conductive items (strict criterion: >= 8.5 mm to ANY MAINS component housing, worst case, no credit for housings)
OFF=[k for k in ('LAN WIZ850io','LAN adapter','LAN adapter J1','J1 IDC socket','LAN bracket','LAN ribbon','J9 IDC socket','HMI harness','J7 header on HMI','hmi',
                 'antenna coax 1.37','SMA bulkhead','antenna cable 1.13','FPC antenna 146153','whip (external)','LAN RJ45 plug','plug USB-C overmold','screw1 M3x14','screw2 M3x14','screw3 M3x14') if k in bodies]
ONB=[k for k in ('J6','J9','J5','U2','BT1') if k in bodies]
PCBM=set(parts)|{'pcb','J9 IDC socket','HMI harness','plug USB-C overmold','antenna coax 1.37','antenna cable 1.13'}
SH=[(0,0,0)]+[(s*.2,0,0) for s in(-1,1)]+[(0,s*.2,0) for s in(-1,1)]+[(0,0,s*.2) for s in(-1,1)]+[(sx*.2,sy*.2,0) for sx in(-1,1) for sy in(-1,1)]
def dsh(item,target_w,target_on_pcb=True):
    A=get(item); out=[]
    for v in SH:
        # PCB-mounted targets (MAINS parts) move with the PCB; off-board items move only if PCB-mounted themselves
        if target_on_pcb and item not in PCBM: out.append(_g(A).distance(_g(target_w.translate(v))))
        else: out.append(_g(A).distance(_g(target_w)))
    return min(out)
REQ=8.5; TOLW=0.3   # project reinforced layout rule; moulded-body tolerance subtracted in the worst case
ins=[]
for m in OFF+ONB:
    dp=dsh(m,live); dh=min((dsh(m,v),k) for k,v in HALF.items()); dhs=min((dsh(m,parts[k]),k) for k in MB)
    row=dict(item=m,kind='off-board' if m in OFF else 'on-board',pins_wc=round(dp-TOLW,2),live_half_wc=round(dh[0]-TOLW,2),live_half=dh[1],housing_wc=round(dhs[0]-TOLW,2),housing=dhs[1])
    row['strict']='PASS' if row['housing_wc']>=REQ and row['pins_wc']>=REQ else 'FAIL'
    row['level_c']='PASS' if row['live_half_wc']>=REQ and row['pins_wc']>=REQ else 'FAIL'
    ins.append(row); print('  INS %-22s %-9s pins %6.2f | live-half %6.2f (%s) | housing %6.2f (%s) | strict %s | level-C %s'%(m,row['kind'],row['pins_wc'],row['live_half_wc'],dh[1],row['housing_wc'],dhs[1],row['strict'],row['level_c']))
# cable movement envelopes (+-3 mm between fixed ends)
env={}
for name,P_ in (('antenna cable',COAX),('LAN ribbon',RIB if LANV in ('T0','T1','T2') else None)):
    if not P_: continue
    E=route(P_[1:-1],(2.0 if name=='antenna cable' else 1.6)+6.0)
    env[name]=dict(live_half=min((round(dist(E,v),2),k) for k,v in HALF.items()),housing=min((round(dist(E,parts[k]),2),k) for k in MB),pins=round(dist(E,live),2))
H_=[(_cx,_cy,ZT+8.5),(_cx,-18.6,ZT+11.0),(_cx,-18.6,40.0),(10.0,-18.6,40.0),(HJ[0],HJ[1],42.0),(HJ[0],HJ[1],46.2)]
E=route(H_[1:-1],2.6+6.0); env['HMI harness']=dict(live_half=min((round(dist(E,v),2),k) for k,v in HALF.items()),housing=min((round(dist(E,parts[k]),2),k) for k in MB),pins=round(dist(E,live),2))
print('  ENVELOPES +-3 mm:',env)
# worst-case fit (same method as R7C)
ENC={'cover','base','coax clip (cover)','J9 hold-down (cover)','cable clip 1 (cover)','cable clip 2 (cover)'}; MOULD={'J1','K3','K4','PS1','BT1','J6','LAN WIZ850io','RV1','J9 IDC socket','LAN RJ45 plug','plug USB-C overmold','SMA insulating boot','J1 IDC socket','LAN adapter J1'}
def gapsh(p,q,v):
    A=get(p); B=get(q)
    if p in PCBM and q not in PCBM: A=A.translate(v)
    elif q in PCBM and p not in PCBM: B=B.translate(v)
    return _g(A).distance(_g(B))
TP=[(a,b) for a,b in [('J1','cover'),('LAN WIZ850io','cover'),('LAN RJ45 plug','cover'),('LAN adapter','K4'),('LAN adapter','K3'),('J1 IDC socket','K3'),('J1 IDC socket','K4'),('LAN adapter J1','K4'),('LAN adapter J1','LAN bracket'),('J1 IDC socket','HMI harness'),('LAN ribbon','HMI harness'),('LAN ribbon','K3'),('HMI harness','K4'),('J6','K4'),('BT1','PS1'),(CABLE,'K4'),(CABLE,'PS1'),(CABLE,'HMI harness'),(CABLE,'LAN ribbon'),(CABLE,'cover'),(CABLE,'hmi'),('FPC antenna 146153','hmi'),('FPC antenna 146153','LAN WIZ850io'),('plug USB-C overmold','base'),('plug USB-C overmold','cover'),('RV1','cover'),('PS1','cover'),('J9 IDC socket','cover'),('J9 IDC socket','screw3 M3x14'),('J9 IDC socket','J9 hold-down (cover)'),('LAN ribbon','J9 hold-down (cover)'),('J1 IDC socket','LAN bracket'),('LAN ribbon','LAN bracket'),('LAN ribbon','U2'),('LAN ribbon','K4'),('LAN ribbon','LAN adapter'),('LAN ribbon','LAN WIZ850io'),('J9','cover'),('LAN adapter J1','HMI harness'),(CABLE,'cable clip 1 (cover)'),(CABLE,'cable clip 2 (cover)')] if a in bodies or a=='cover' if b in bodies or b=='cover']
tol=[]
for p,q in TP:
    g=[gapsh(p,q,v) for v in SH]; nom=g[0]; mn=min(g)
    wc=mn-(0.3 if (p in MOULD or q in MOULD) else 0)-(0.2 if (p in ENC or q in ENC) else 0)
    tol.append(dict(pair='%s / %s'%(p,q),nominal=round(nom,2),worst_case=round(wc,2)))
    print('  TOL %-42s nom %6.2f worst %6.2f %s'%(p+' / '+q,nom,wc,'<0 RISK' if wc<=0 else ('<0.3 TIGHT' if wc<0.3 else '')))
# assembly sequence: cables are mated with the cover held 30 mm above its seat (vertical lift) -> extra length the free span must hide when closed
def plen(P_,lift,cover_end):
    n=len(P_)-1; Q=[]
    for i,(x,y,z) in enumerate(P_):
        f=i/n if cover_end=='last' else 1-i/n
        Q.append((x,y,z+lift*f))          # free cable: lift shared linearly from the PCB end (0) to the cover end (full)
    return sum(math.dist(a,b) for a,b in zip(Q,Q[1:]))
asm_seq={}
for name,P_,ce in ((CABLE,COAX,'last'),('LAN ribbon',RIB if LANV in ('T1','T2','T0') else None,'first'),('HMI harness',H_,'last')):
    if not P_: continue
    L0=sum(math.dist(a,b) for a,b in zip(P_,P_[1:])); L30=plen(P_,30,ce); asm_seq[name]=dict(closed=round(L0,1),lift30=round(L30,1),slack=round(L30-L0,1))
print('  ASSEMBLY (cover lifted 30 mm to mate):',asm_seq)
# RD-167 per-item geometry: nearest points (nominal) between each strict-FAIL item and the MAINS housing / live half
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def npair(A,B_):
    e=BRepExtrema_DistShapeShape(_g(A).wrapped,_g(B_).wrapped); e.Perform()
    p,q=e.PointOnShape1(1),e.PointOnShape2(1); return round(e.Value(),2),[round(p.X(),2),round(p.Y(),2),round(p.Z(),2)],[round(q.X(),2),round(q.Y(),2),round(q.Z(),2)]
peritem={}
for r in ins:
    if r['strict']=='FAIL' or r['item'] in ('J9','LAN ribbon','J9 IDC socket'):
        A=get(r['item']); hk=r['housing']; lk=r['live_half']
        peritem[r['item']]=dict(housing=dict(ref=hk,nominal=npair(A,parts[hk])),live_half=dict(ref=lk,nominal=npair(A,HALF[lk])),pins=npair(A,live)[0])
        print('  ITEM',r['item'],peritem[r['item']])
for _p,_q in (('J9 IDC socket','cover'),('J9','cover'),('plug USB-C overmold','cover')):
    if _p in bodies: _d=npair(get(_p),cover); peritem['%s / %s'%(_p,_q)]=_d; print('  PAIR',_p,_q,_d)
for n,s in solids.items(): print(n,'valid',s.val().isValid())
json.dump(dict(peritem=peritem,variant=TAG,lan=LANV,antenna=ANTV,laninfo=LANINFO,interference=bad,insulation=ins,envelopes=env,tolerance=tol,assembly=asm_seq,coax=COAX,coax_len=COAX_LEN,rib=RIB if LANV in ('T0','T1','T2') else None),open('eval_%s.json'%TAG,'w'),indent=1)
if os.environ.get('EXPORT'):
    cover_print=cover
    for k in [k for k in OPT if k.endswith('(cover)')]: cover_print=cover_print.union(OPT[k])   # hold-down ledge and cable clips are printed with the cover
    for n,s in (('base',base),('cover',cover_print),('foot',foot),('button',btn)): ex.export(s,f'svc100_din_{n}_{TAG}.step'); ex.export(s,f'svc100_din_{n}_{TAG}.stl',tolerance=.05,angularTolerance=.2)
    for k,fn in (('LAN bracket','lan_bracket'),('LAN blank insert','lan_blank_insert'),('grommet (TPE)','grommet')):
        if k in OPT: ex.export(OPT[k],f'svc100_din_{fn}_{TAG}.step'); ex.export(OPT[k],f'svc100_din_{fn}_{TAG}.stl',tolerance=.05,angularTolerance=.2)
    if LANV!='T3': ex.export(lan_blank,f'svc100_din_lan_blank_insert_{TAG}.stl',tolerance=.05,angularTolerance=.2)
    asm=cq.Assembly(name='SVC-100_DIN_'+TAG)
    asm.add(base,name='base',color=cq.Color(.25,.28,.31));asm.add(cover,name='cover',color=cq.Color(.9,.91,.92));asm.add(foot,name='foot');asm.add(btn,name='button')
    asm.add(pcb,name='pcb',color=cq.Color(.05,.4,.25));asm.add(hmi,name='hmi',color=cq.Color(.05,.4,.25))
    for k,p in parts.items(): asm.add(cq.Workplane(obj=sh(p)),name=k)
    for k,p in OPT.items():
        if not k.startswith(('screwdriver','wire ')): asm.add(cq.Workplane(obj=sh(p)),name=k.replace(' ','_').replace('.','p').replace('(','').replace(')',''),color=cq.Color(.8,.6,.2))
    asm.export(f'svc100_din_assembly_{TAG}.step')
