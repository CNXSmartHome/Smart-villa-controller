#!/usr/bin/env python3
"""SVC-100 DIN EVT-R7C (reviewer corrections C1/C2: antenna re-route away from PS1/K4, insulated feedthrough + strain relief, worst-case tolerance). Based on EVT-R6 (RD-55 concept B2: H3 moved, HMI shortened, nose WIZ850io, harness re-routed). Derived from the EVT-R2 layout check (RD-28 J6 + harness, RD-29 RV1 + barrier opening) (R1.2 enclosure unchanged, part positions from the EVT KiCad board). R1.2 enclosure, 6 modules, DIN 43880-style profile. Units mm.  pip install cadquery ; python3 gen_case.py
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
**{'U%d'%(11+i):('SMDIP-4_W7.62mm',25,-9.5-5.9*i,0) for i in range(4)},'C1':('CP_Elec_8x10.5',-14.6,-9.5,0),'C8':('CP_Elec_6.3x5.8',-5.5,-5.9,90),'BT1':('BatteryHolder_Keystone_3000_1x12mm',39.2,8.5,0),'J9':('IDC-Header_2x08_P2.54mm_Vertical',41.0,-10.5,0)}
# ---- EVT: take part origins from the EVT KiCad placement (KiCad X,Y,rot,bottom -> board x=X-100, y=82.5-Y)
import json as _j
_E=_j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'positions_r7.json')))
BOTTOM=set()
for _r in list(PLACE):
    if _r in _E:
        _X,_Y,_a,_b=_E[_r]; PLACE[_r]=(PLACE[_r][0],round(_X-100,3),round(82.5-_Y,3),_a)
        if _b: BOTTOM.add(_r)
DIM={ # local solid in footprint coords with Y up, z from PCB top
'Fuse_Schurter_UMT-H_5.3x16.0mm':[(0,0,0,15.4,5.35,5.35)],'RV_Disc_D15.5mm_W11mm_P7.5mm':[(3.75,-3.35,0,17.0,11.0,22.0)],
'Converter_ACDC_MeanWell_IRM-10-xx_THT':[(19.25,-1.5,0,45.7,25.4,21.5)]+[(x,y,-4.5,1,1,4.6) for x,y in ((0,0),(0,-10.75),(38.5,-10.75),(38.5,-2.75))],
'RJ45_Hanrun_HR911105A_Horizontal':[(4.44,-6.61,0,16.04,21.3,13.5)],'ESP32-WROOM-32UE':[(0,0,0,18,19.2,3.2)],'IDC-Header_2x08_P2.54mm_Vertical':[(1.27,-8.89,0,8.75,27.98,9.0)]}   # Wurth 61201621621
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
UX=23.5; cover=cover.cut(win(UX,yB,SPLIT-1,13.9,6.8)); base=base.cut(box(UX,yB,ZB-.8,13.9,5.2,10))   # clears 12.35 x 6.5 USB-C overmold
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
bodies={**{k:(v,'part '+SRC[k]) for k,v in parts.items()},'pcb':(pcb,'pcb'),'hmi':(hmi,'pcb'),**{k:(v,'accessory') for k,v in OPT.items()}}
bb={k:v[0].val().BoundingBox() if len(v[0].vals())==1 else cq.Compound.makeCompound(v[0].vals()).BoundingBox() for k,v in bodies.items()}; bb['base']=base.val().BoundingBox(); bb['cover']=cover.val().BoundingBox()
sh=lambda w:w.val() if len(w.vals())==1 else cq.Compound.makeCompound(w.vals())
def hit(p,q):
    A,B=bb[p],bb[q]
    return not(A.xmax<=B.xmin or B.xmax<=A.xmin or A.ymax<=B.ymin or B.ymax<=A.ymin or A.zmax<=B.zmin or B.zmax<=A.zmin)
allow={('pcb',k) for k in parts}|{('LAN WIZ850io','LAN adapter'),('LAN adapter','LAN adapter J1'),('LAN adapter','LAN bracket'),('LAN WIZ850io','LAN RJ45 plug'),('J9','J9 IDC socket'),('LAN ribbon','J9 IDC socket'),('LAN ribbon','J1 IDC socket'),('LAN adapter J1','J1 IDC socket'),('LAN adapter','LAN adapter J1')}|{('cover','screw%d M3x14'%i) for i in(1,2,3)}|{('antenna coax 1.37','SMA bulkhead'),('antenna coax 1.37','SMA insulating boot'),('SMA bulkhead','SMA insulating boot'),('antenna coax 1.37','coax clip (cover)'),('coax clip (cover)','cover'),('SMA insulating boot','cover'),('SMA bulkhead','cover'),('HMI harness','J6'),('HMI harness','J7 header on HMI'),('hmi','J7 header on HMI'),('J5','plug USB-C overmold')}
names=['base','cover']+list(bodies); get=lambda n:base if n=='base' else cover if n=='cover' else bodies[n][0]
for p,q in itertools.combinations(names,2):
    if not hit(p,q) or (p,q) in allow or (q,p) in allow or (p=='base' and q=='cover'): continue
    v=sum(x.Volume() for x in [sh(get(p)).intersect(sh(get(q)))]) if True else 0
    if v>.05: bad.append((p,q,round(v,2)))
for a_,b_ in (('base-cover',vol(base,cover)),('base-foot',vol(base,foot)),('cover-button',vol(cover,btn))):
    if b_>.05: bad.append((a_,round(b_,2)))
def gap(p,q): return sh(get(p)).distance(sh(get(q)))
rep=[('RV1 (TMOV max height) to cover',gap('RV1','cover')),('PS1 to cover',gap('PS1','cover')),('J1 to cover',gap('J1','cover')),('C1 to cover',gap('C1','cover')),('HMI harness to K4 (relay body)',gap('HMI harness','K4')),('HMI harness to LAN bracket',gap('HMI harness','LAN bracket')),('HMI harness to LAN adapter',gap('HMI harness','LAN adapter')),('HMI harness to LAN adapter J1',gap('HMI harness','LAN adapter J1'))]
MB=['J1','F1','F2','RV1','PS1','K1','K2','K3','K4']; MET=['screw1 M3x14','screw2 M3x14','screw3 M3x14','LAN WIZ850io','LAN adapter','LAN bracket','LAN ribbon','J9','SMA bulkhead','SMA insulating boot','antenna coax 1.37','HMI harness','J5','J6','BT1','hmi']
metal=[]
for m in MET:
    d,k=min((gap(k,m),k) for k in MB); metal.append((m,k,round(d,2)))
rep+=[('RV1 to J1',gap('RV1','J1')),('RV1 to F1',gap('RV1','F1')),('RV1 barrier to PS1',gap('RV1 barrier Formex 0.43','PS1')),
 ('LAN RJ45 to cover (side wall)',gap('LAN WIZ850io','cover')),('LAN module to HMI',gap('LAN WIZ850io','hmi')),('LAN adapter to HMI',gap('LAN adapter','hmi')),('LAN bracket to HMI',gap('LAN bracket','hmi')),
 ('LAN RJ45 plug to cover',gap('LAN RJ45 plug','cover')),('LAN bracket to K4',gap('LAN bracket','K4')),('LAN adapter J1 to K4',gap('LAN adapter J1','K4')),('J1 IDC socket to K4',gap('J1 IDC socket','K4')),('J1 IDC socket to HMI',gap('J1 IDC socket','hmi')),('LAN ribbon to HMI harness',gap('LAN ribbon','HMI harness')),('LAN ribbon to K4',gap('LAN ribbon','K4')),('LAN keying bar to module (correct orientation)',gap('LAN bracket','LAN WIZ850io')),('LAN adapter to F2 (mains)',gap('LAN adapter','F2')),('J9 IDC socket to cover',gap('J9 IDC socket','cover')),
 ('screw3 (new H3) to J9',gap('screw3 M3x14','J9')),('screw3 to J5',gap('screw3 M3x14','J5')),('LAN module to screw1',gap('LAN WIZ850io','screw1 M3x14'))]
rf=[]
for m in ('antenna coax 1.37','SMA bulkhead','SMA insulating boot'):
    for k in ['PS1','J1','F1','F2','RV1','K1','K2','K3','K4']+[x for x in parts if x.startswith('RV') and x!='RV1']:
        if k in parts: rf.append((m,k,round(gap(m,k),2)))
rep+=[('antenna coax 1.37 to PS1',gap('antenna coax 1.37','PS1')),('SMA bulkhead to PS1',gap('SMA bulkhead','PS1')),('antenna coax 1.37 to cover',gap('antenna coax 1.37','cover')),('antenna coax 1.37 to HMI harness',gap('antenna coax 1.37','HMI harness')),('antenna coax 1.37 to K4',gap('antenna coax 1.37','K4')),('antenna coax 1.37 to J6',gap('antenna coax 1.37','J6')),('antenna coax 1.37 to J5',gap('antenna coax 1.37','J5')),('SMA boot to J9 IDC socket',gap('SMA insulating boot','J9 IDC socket')),('antenna coax 1.37 to J9 IDC socket',gap('antenna coax 1.37','J9 IDC socket')),('antenna coax 1.37 to USB plug',gap('antenna coax 1.37','plug USB-C overmold'))]
print('RF coax/SMA to MAINS-side bodies:',sorted(rf,key=lambda r:r[2])[:8])
print('BOTTOM parts modelled:',sorted(BOTTOM)); print('INTERFERENCE:',bad or 'none'); print('mains bodies to metal/SELV accessories:',metal)
for n,g_ in rep: print('  gap %-32s %.2f mm'%(n,g_))
json.dump(dict(bottom=sorted(BOTTOM),interference=bad,gaps=rep,metal=metal,rf_to_mains=rf,source=SRC,accessories=list(OPT),lan=dict(RJ45_x=[RJ_X0,RJ_X1],module_pcb_x=[MP_X0,MP_X1],adapter_x=[AD_X0,AD_X1],adapter_z=[AZ0,AZ1],opening=OPEN,hmi_right=HMI_R,key_z=KEY_Z,ribbon_len=RIB_LEN,coax=COAX,coax_len=COAX_LEN,sma=SMA)),open('interference_r7c.json','w'),indent=1)
ex.export(lan_blank,'svc100_din_lan_blank_insert_r7c.step'); ex.export(lan_br,'svc100_din_lan_bracket_r7c.step')
for n,s in (('base',base),('cover',cover)):
    b=s.val().BoundingBox(); print(n,'bbox %.1f x %.1f x %.1f z %.1f..%.1f'%(b.xlen,b.ylen,b.zlen,b.zmin,b.zmax))
for n,s in solids.items():
    ex.export(s,f'svc100_din_{n}_r7c.step'); ex.export(s,f'svc100_din_{n}.stl',tolerance=.05,angularTolerance=.2)
asm=cq.Assembly(name='SVC-100_DIN_R7C')
grey=cq.Color(.9,.91,.92); 
asm.add(base,name='base',color=cq.Color(.25,.28,.31));asm.add(cover,name='cover',color=grey);asm.add(foot,name='foot',color=cq.Color(.95,.5,.1));asm.add(btn,name='button',color=cq.Color(.95,.5,.1))
asm.add(pcb,name='pcb',color=cq.Color(.05,.4,.25));asm.add(hmi,name='hmi',color=cq.Color(.05,.4,.25))
col=lambda k:cq.Color(.25,.6,.35) if k[:2] in('J1','J2','J3') else cq.Color(.75,.77,.8) if k[:2] in('J4','J5') else cq.Color(.2,.35,.75) if k[:2]=='RV' else cq.Color(.16,.16,.18)
for k,p in parts.items(): asm.add(cq.Workplane(obj=sh(p)),name=k,color=col(k))
for k in ('screw1 M3x14','screw2 M3x14','screw3 M3x14','antenna coax 1.37','SMA bulkhead','SMA insulating boot','coax clip (cover)','HMI harness','J7 header on HMI','LAN WIZ850io','LAN adapter','LAN adapter J1','LAN bracket','J9 IDC socket','LAN ribbon'): asm.add(cq.Workplane(obj=sh(OPT[k])),name=k.replace(' ','_').replace('.','p'),color=cq.Color(.8,.6,.2))
asm.export('svc100_din_assembly_r7c.step')
out=cq.Workplane('XY').rect(PCB_W,PCB_H).extrude(1)
for x,y in HOLES: out=out.cut(cyl(x,y,-1,3.4,4))
ex.export(out.section(),'svc100_din_pcb_outline.dxf')
json.dump(dict(pcb=[PCB_W,PCB_H],holes=HOLES,place={k:list(v) for k,v in PLACE.items()},sma=SMA,hmi=dict(size=[HMI_R+47,24],center=[(-47+HMI_R)/2,0],leds=HX,button=BTN,holes=HB)),open('placement_r7c.json','w'),indent=1)
os.makedirs('/tmp/s12r7c',exist_ok=True)
for k,p in list(parts.items())+[('pcb',pcb),('hmi',hmi)]+[(k,v) for k,v in OPT.items() if not k.startswith('screwdriver')]: ex.export(cq.Workplane(obj=sh(p)),'/tmp/s12r7c/%s.stl'%k.replace(' ','_'),tolerance=.1)

# ======================= R7C C2/C3: live-part model, cable-movement envelope, worst-case tolerance =======================
# MAINS live conductive parts, from the KiCad pads of the MAINS nets (iso_check net list) as pin/solder-joint cylinders
# (lead + fillet from ZB-1.8 to ZT+1.5) and, for parts whose internal live metal is not drawn, the live half of the housing.
MAINS_PADS={'J1':[(J1P[i],37.7) for i in USED],'PS1':[(-32.8,13.35),(-43.55,13.35)],
 **{'K%d'%(i+1):[(-9.65+10*i,9.20),(-9.65+10*i,16.20)] for i in range(4)}}
for r in ('F1','F2','RV1'):
    b_=bb[r]; MAINS_PADS[r]=[(b_.xmin+.5,(b_.ymin+b_.ymax)/2),(b_.xmax-.5,(b_.ymin+b_.ymax)/2)]
live=None
for r,pts in MAINS_PADS.items():
    for x,y in pts:
        c=cyl(x,y,ZB-1.8,2.2,PCB_T+3.3); live=c if live is None else live.union(c)
LIVE_HALF={}
for i in range(4):   # G5NB: coil pins at Y=-2.3 (SELV end), COM/NO at Y=9.2/16.2 -> contact half of the housing taken as live-enclosing
    b_=bb['K%d'%(i+1)]; LIVE_HALF['K%d contact half'%(i+1)]=bx(b_.xmin,b_.xmax,(b_.ymin+b_.ymax)/2,b_.ymax,ZT,b_.zmax)   # above the PCB; pins below are in 'live'
b_=bb['PS1']; LIVE_HALF['PS1 input half']=bx(b_.xmin,b_.xmax,(b_.ymin+b_.ymax)/2,b_.ymax,ZT,b_.zmax)   # AC pins at Y=13.35, DC out at Y=-25.15
for r in ('J1','F1','F2','RV1'): LIVE_HALF[r+' body']=parts[r]
SELV_METAL=['SMA bulkhead','antenna coax 1.37','LAN WIZ850io','LAN adapter','LAN adapter J1','LAN bracket','LAN ribbon','J1 IDC socket','J9','J9 IDC socket','HMI harness','J6','J5','plug USB-C overmold','BT1','screw1 M3x14','screw2 M3x14','screw3 M3x14','U2','hmi','J7 header on HMI']
_g=lambda w:sh(w)
def dist(a,b): return _g(a).distance(_g(b))
ins=[]
for m in SELV_METAL:
    w=get(m)
    dp=dist(w,live); dh=min((dist(w,v),k) for k,v in LIVE_HALF.items())
    db=min((gap(k,m),k) for k in MB)
    ins.append(dict(item=m,to_live_pins=round(dp,2),to_live_region=round(dh[0],2),live_region=dh[1],to_mains_housing=round(db[0],2),housing=db[1]))
# coax free-movement envelope between the fixed points (U.FL plug, cover clip): +-3 mm around the nominal route
ENV=route(COAX[1:-1],2.0+2*3.0)
env=dict(to_live_pins=round(dist(ENV,live),2),to_live_region=min((round(dist(ENV,v),2),k) for k,v in LIVE_HALF.items()),
         to_mains_housing=min((round(gap_ if True else 0,2),k) for k,gap_ in [(k,dist(ENV,parts[k])) for k in MB] for _ in [0]) if False else min((round(dist(ENV,parts[k]),2),k) for k in MB))
print('INSULATION (SELV metal -> MAINS):'); [print('  %-22s pins %6.2f | live region %6.2f (%s) | housing %6.2f (%s)'%(d['item'],d['to_live_pins'],d['to_live_region'],d['live_region'],d['to_mains_housing'],d['housing'])) for d in ins]
print('COAX MOVEMENT ENVELOPE (+-3 mm):',env)
ENV6=route(COAX[1:-1],2.0+2*6.0)
env6=dict(to_live_pins=round(dist(ENV6,live),2),to_live_region=min((round(dist(ENV6,v),2),k) for k,v in LIVE_HALF.items()),to_mains_housing=min((round(dist(ENV6,parts[k]),2),k) for k in MB))
print('COAX MOVEMENT ENVELOPE (+-6 mm, longer service loop):',env6)
# worst-case tolerance: PCB + PCB-mounted parts shifted +-0.2 mm X/Y (M3 in 3.4 mm hole) and +-0.2 mm Z (printed bosses);
# moulded body tolerance 0.3 mm and printed enclosure tolerance 0.2 mm subtracted where those bodies take part.
PCBM=set(parts)|{'pcb','J9 IDC socket','HMI harness','plug USB-C overmold','antenna coax 1.37'}
ENC={'cover','base','coax clip (cover)'}
def gapsh(p,q,v):
    A=get(p); B=get(q)
    if p in PCBM and q not in PCBM: A=A.translate(v)
    elif q in PCBM and p not in PCBM: B=B.translate(v)
    return _g(A).distance(_g(B))
TP=[('J1','cover'),('J1 IDC socket','K3'),('LAN adapter','K3'),('LAN ribbon','K3'),('LAN WIZ850io','cover'),('LAN RJ45 plug','cover'),('LAN adapter','K4'),('LAN adapter J1','K4'),('J1 IDC socket','K4'),('HMI harness','K4'),('J6','K4'),('BT1','PS1'),
    ('antenna coax 1.37','K4'),('antenna coax 1.37','PS1'),('SMA bulkhead','PS1'),('antenna coax 1.37','cover'),('SMA insulating boot','J9 IDC socket'),('antenna coax 1.37','J6'),('antenna coax 1.37','HMI harness'),('plug USB-C overmold','base'),('plug USB-C overmold','cover'),('RV1','cover'),('PS1','cover')]
SH=[(0,0,0)]+[(s*.2,0,0) for s in(-1,1)]+[(0,s*.2,0) for s in(-1,1)]+[(0,0,s*.2) for s in(-1,1)]+[(sx*.2,sy*.2,0) for sx in(-1,1) for sy in(-1,1)]
MOULD={'J1','K3','K4','PS1','BT1','J6','LAN WIZ850io','RV1','J9 IDC socket','LAN RJ45 plug','plug USB-C overmold','SMA insulating boot'}
tol=[]
for p,q in TP:
    g=[gapsh(p,q,v) for v in SH]; nom=g[0]; mn=min(g)
    wc=mn-(0.3 if (p in MOULD or q in MOULD) else 0)-(0.2 if (p in ENC or q in ENC) else 0)
    tol.append(dict(pair='%s / %s'%(p,q),nominal=round(nom,2),min_shift=round(mn,2),worst_case=round(wc,2)))
    print('  TOL %-40s nom %5.2f  shift-min %5.2f  worst %5.2f %s'%(p+' / '+q,nom,mn,wc,'<0 RISK' if wc<=0 else ('<0.3 TIGHT' if wc<0.3 else '')))
json.dump(dict(insulation=ins,coax_envelope=env,coax_envelope_6mm=env6,tolerance=tol,shifts=SH,coax=COAX,coax_len=COAX_LEN),open('tolerance_insulation_r7c.json','w'),indent=1)
