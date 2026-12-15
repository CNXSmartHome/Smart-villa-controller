#!/usr/bin/env python3
"""SVC-100 DIN R1 enclosure, 6 modules, DIN 43880-style profile. Units mm.  pip install cadquery ; python3 gen_case.py
X = width, +Y = top (mains side), Z = out of the rail. Z=0 is the face that sits on the rail."""
import cadquery as cq, itertools, json, sys
from cadquery import exporters as ex
W,H=105.0,90.0; T=2.0; FL=2.5               # outer size, wall, floor
PCB_W,PCB_H,PCB_T=100.0,85.0,1.6; ZB=7.5; ZT=ZB+PCB_T
SPLIT=ZT; SH=35.0; D=62.0; NOSE=44.6         # split plane, shoulder height, total depth, nose height (45 mm slot)
HOLES=[(45,37),(-45,-36),(45.5,-2)]
CL=0.25
def box(x,y,z0,dx,dy,dz): return cq.Workplane('XY').box(dx,dy,dz,centered=(True,True,False)).translate((x,y,z0))
def cyl(x,y,z0,d,h): return cq.Workplane('XY').circle(d/2).extrude(h).translate((x,y,z0))
# ---- component envelopes (x,y,dx,dy,height) -> also the PCB placement source
J1P=[-43.6+5.08*i for i in range(9)]; J1X=sum(J1P)/9; USED=[0,2,4,5,6,7,8]
J2P=[-20.5+3.5*i for i in range(3)]; J3P=[-8.25+3.5*i for i in range(8)]
COMP={
 'J1 220V':(J1X,37.3,45.8,9.8,10.0),'F1':(-39,26.8,8.6,8.6,8),'RV1':(-27.5,26.8,12,4.8,16),'PS1 IRM-10':(-34.3,-2.9,25.4,45.7,21.5),
 'K1':(-12,9.6,7.2,20.5,15.3),'K2':(-2,9.6,7.2,20.5,15.3),'K3':(8,9.6,7.2,20.5,15.3),'K4':(18,9.6,7.2,20.5,15.3),
 'RV2':(-12,26.5,9,4.4,12.5),'RV3':(-2,26.5,9,4.4,12.5),'RV4':(8,26.5,9,4.4,12.5),'RV5':(18,26.5,9,4.4,12.5),'F2':(29,26.8,8.6,8.6,8),
 'U2 ESP32':(10,-16.8,18,19.2,3.3),'C1':(-14.5,-9.5,8.3,8.3,10.5),'U1 buck':(-15,-17.5,8,5.5,2),'U3 CH340':(-5,-15,6.2,10,1.8),
 'U11-14 opto':(25,-18,10,23,3.6),'U6 W5500':(36.5,-12,9,9,1.6),'U4 RS485':(-17,-27,6,5,1.8),'J6 HMI':(2,-30.2,24,4.5,7),
 'J2 RS485':(-17,-38.2,10.5,7.6,8.6),'J3 DI':(4,-38.2,28,7.6,8.6),'J5 USB-C':(24.3,-39.6,9.2,7.4,3.3),'J4 RJ45':(38.2,-31.9,16.1,21.6,13.5),
}
SMA=(-33,21.0)
parts={k:box(v[0],v[1],ZT,v[2],v[3],v[4]) for k,v in COMP.items()}
pcb=box(0,0,ZB,PCB_W,PCB_H,PCB_T)
for x,y in HOLES: pcb=pcb.cut(cyl(x,y,ZB-1,3.4,4))
hmi=box(-3.5,0,54.4,87,24,1.6); HX=[-36,-24,-6,2,10,18]; BTN=31
HB=[(-44,9),(37,9),(-44,-9),(37,-9)]
for x,y in HB: hmi=hmi.cut(cyl(x,y,54,2.4,3))
# ---- BASE
base=box(0,0,0,W,H,SPLIT).edges('|Z').fillet(1.5).cut(box(0,0,FL,W-2*T,H-2*T,SPLIT))
lip=box(0,0,SPLIT-2,W-2*T+0.01,H-2*T+0.01,1.8)
for x,y in HOLES:
    base=base.union(cyl(x,y,FL-.1,8,ZB-FL+.1)).cut(cyl(x,y,-1,3.4,20)).cut(cyl(x,y,-1,6.2,3.2+1-1.2))
for x,y,dx,dy in [(-49.6,30,3,16),(-49.6,-14,3,20),(49.6,16,3,14),(-20,41.6,30,3),(10,-41.7,20,3)]:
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
for i in USED: cover=cover.cut(win(J1P[i],yT,SPLIT-1,3.8,7.5)).cut(cyl(J1P[i],37.0,SH-5,4.0,10))
for p in J2P+J3P: cover=cover.cut(win(p,yB,SPLIT-1,2.7,6.8)).cut(cyl(p,-38.0,SH-5,3.0,10))
c=COMP['J5 USB-C']; cover=cover.cut(win(c[0],yB,SPLIT-1,10.4,5.0))
c=COMP['J4 RJ45']; cover=cover.cut(win(c[0],yB,SPLIT-1,16.7,14.9))
cover=cover.cut(cq.Workplane('XZ').circle(3.25).extrude(8,both=True).translate((SMA[0],yB,SMA[1])))
for x in [v*4.0 for v in range(-11,12)]:           # 1.8 mm vents on both end walls, high up (chimney over PS1/relays)
    if abs(x-HOLES[0][0])>5: cover=cover.cut(box(x,yT,25,1.8,8,6.5))
    if abs(x-SMA[0])>6 and abs(x+45)>5: cover=cover.cut(box(x,yB,25.5,1.8,8,6))
for x in [v*4.0 for v in range(-11,12)]:            # nose vents above the 45 mm slot line
    for s in(-1,1): cover=cover.cut(box(x,s*NOSE/2,39,1.8,8,8))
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
solids=dict(base=base,cover=cover,foot=foot,button=btn); bad=[]
for n,s in solids.items(): print(n,'solids',s.solids().size(),'valid',s.val().isValid(),'vol cm3 %.1f'%(s.val().Volume()/1000))
for (n,s),(k,p) in itertools.product([('base',base),('cover',cover)],list(parts.items())+[('pcb',pcb),('hmi',hmi)]):
    v=vol(s,p); 
    if v>.05: bad.append((n,k,round(v,2)))
for (k,p),(l,q) in itertools.combinations(parts.items(),2):
    if vol(p,q)>.05: bad.append((k,l,'overlap'))
for k,v in COMP.items():
    if k[:2] in('J1','J2','J3','J4','J5'): continue
    if abs(v[0])+v[2]/2>PCB_W/2 or abs(v[1])+v[3]/2>PCB_H/2: bad.append((k,'off board'))
for k,v in COMP.items():
    for x,y in HOLES:
        dx=max(abs(x-v[0])-v[2]/2,0);dy=max(abs(y-v[1])-v[3]/2,0)
        if (dx*dx+dy*dy)**.5<3.75: bad.append((k,'near hole',(x,y)))
bad+= [('base-cover',round(vol(base,cover),2))] if vol(base,cover)>.05 else []
bad+= [('base-foot',round(vol(base,foot),2))] if vol(base,foot)>.05 else []
bad+= [('cover-hmi-btn',)] if vol(cover,btn)>.05 else []
print('INTERFERENCE:',bad or 'none')
for n,s in (('base',base),('cover',cover)):
    b=s.val().BoundingBox(); print(n,'bbox %.1f x %.1f x %.1f z %.1f..%.1f'%(b.xlen,b.ylen,b.zlen,b.zmin,b.zmax))
for n,s in solids.items():
    ex.export(s,f'svc100_din_{n}.step'); ex.export(s,f'svc100_din_{n}.stl',tolerance=.05,angularTolerance=.2)
asm=cq.Assembly(name='SVC-100_DIN_R1')
grey=cq.Color(.9,.91,.92); 
asm.add(base,name='base',color=cq.Color(.25,.28,.31));asm.add(cover,name='cover',color=grey);asm.add(foot,name='foot',color=cq.Color(.95,.5,.1));asm.add(btn,name='button',color=cq.Color(.95,.5,.1))
asm.add(pcb,name='pcb',color=cq.Color(.05,.4,.25));asm.add(hmi,name='hmi',color=cq.Color(.05,.4,.25))
for k,p in parts.items(): asm.add(p,name=k.replace(' ','_').replace('-','_'),color=cq.Color(.2,.2,.22))
asm.export('svc100_din_assembly.step')
out=cq.Workplane('XY').rect(PCB_W,PCB_H).extrude(1)
for x,y in HOLES: out=out.cut(cyl(x,y,-1,3.4,4))
ex.export(out.section(),'svc100_din_pcb_outline.dxf')
json.dump(dict(pcb=[PCB_W,PCB_H],holes=HOLES,comp=COMP,sma=SMA,hmi=dict(size=[87,24],center=[-3.5,0],leds=HX,button=BTN,holes=HB)),open('placement.json','w'),indent=1)
for k,p in list(parts.items())+[('pcb',pcb),('hmi',hmi)]: ex.export(p,'/tmp/s/%s.stl'%k.replace(' ','_'),tolerance=.1)
