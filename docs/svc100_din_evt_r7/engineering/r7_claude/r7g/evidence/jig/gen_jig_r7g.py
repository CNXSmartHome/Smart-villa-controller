"""SVC-100 DIN EVT-R7G RD-187: SELV bed-of-nails fixture concept for the MAIN board (bottom-side probing).
Inputs: R7G_RD185_checks.json (test points), crtyd.json (courtyards). Units mm.
World frame: X = x_kicad - 50, Y = 125 - y_kicad (board lower-left = 0,0), board bottom at Z = ZB."""
import cadquery as cq, json, math, csv, sys
from cadquery import exporters as ex
CHK,CRT=sys.argv[1],sys.argv[2]
tp=json.load(open(CHK))['main']['testpoints']; cr=json.load(open(CRT))
W2=lambda x,y:(x-50.0,125.0-y)
PL_X0,PL_Y0,PL_W,PL_H,PL_T=-15.0,-15.0,130.0,115.0,10.0     # probe plate (acetal/FR4), board 100x85 in the middle
ZB=PL_T+6.0                                                   # board bottom 6 mm above plate (bottom parts <= 4.0 mm)
POGO_D=1.67   # P75/R75-series receptacle mounting hole (pitch >= 1.91 mm; min TP pitch 2.74 mm)
HOLES={'H1':(146.0,44.2),'H2':(55.0,118.5),'H3':(146.0,121.0)}
plate=cq.Workplane('XY').box(PL_W,PL_H,PL_T,centered=False).translate((PL_X0,PL_Y0,0))
rows=[]
for k,v in tp.items():
    X,Y=W2(v['x'],v['y']); plate=plate.cut(cq.Workplane('XY').circle(POGO_D/2).extrude(PL_T+1).translate((X,Y,-0.5)))
    rows.append(dict(probe=k,net=v['net'],x_mm=round(X,3),y_mm=round(Y,3),hole_mm=POGO_D,probe_type='P75-E2 (cup/crown per pad) in R75-2W',signal=v['net']))
# locating pins (3.0 mm into the 3.2 mm mounting holes) + support posts under the holes
for k,(x,y) in HOLES.items():
    X,Y=W2(x,y)
    plate=plate.union(cq.Workplane('XY').circle(3.0).extrude(ZB-PL_T).translate((X,Y,PL_T)))     # Ø6 support post
    plate=plate.union(cq.Workplane('XY').circle(1.45).extrude(4.0).translate((X,Y,ZB)))         # Ø2.9 locating pin
    rows.append(dict(probe=k,net='locating pin',x_mm=round(X,3),y_mm=round(Y,3),hole_mm=3.2,probe_type='Ø2.9 pin + Ø6 post',signal=''))
# edge support rails (only where no bottom courtyard is within 1 mm)
def free_bottom(X,Y,r):
    x,y=X+50.0,125.0-Y
    return all(not (c['x0']-r<=x<=c['x1']+r and c['y0']-r<=y<=c['y1']+r) for c in cr.values() if c['side']=='B')
posts=[]
for X in range(4,97,6):
    for Y in (2.0,83.0):
        if free_bottom(X,Y,1.5): posts.append((X,Y))
for Y in range(6,80,6):
    for X in (2.0,98.0):
        if free_bottom(X,Y,1.5): posts.append((X,Y))
for (X,Y) in posts: plate=plate.union(cq.Workplane('XY').rect(3,3).extrude(ZB-PL_T).translate((X,Y,PL_T)))
# board envelope (for visual check only) and top pushers on free top-side spots near TP clusters
board=cq.Workplane('XY').box(100,85,1.6,centered=False).translate((0,0,ZB))
def free_top(X,Y,r):
    x,y=X+50.0,125.0-Y
    return all(not (c['x0']-r<=x<=c['x1']+r and c['y0']-r<=y<=c['y1']+r) for c in cr.values() if c['side']=='F')
cands=[(X/2,Y/2) for X in range(6,195) for Y in range(6,165) if free_top(X/2,Y/2,1.5)]
tps=[W2(v['x'],v['y']) for v in tp.values()]
push=[]
for t in tps:
    c=min(cands,key=lambda p:math.dist(p,t))
    if all(math.dist(c,q)>8 for q in push): push.append(c)
top=cq.Workplane('XY')
PZ=ZB+1.6
for (X,Y) in push: top=top.union(cq.Workplane('XY').circle(2.5).extrude(40).translate((X,Y,PZ)))
top=top.union(cq.Workplane('XY').box(PL_W,PL_H,8,centered=False).translate((PL_X0,PL_Y0,PZ+40)))
for (X,Y) in push: rows.append(dict(probe='pusher',net='',x_mm=X,y_mm=Y,hole_mm='',probe_type='Ø5 POM pusher',signal=''))
ex.export(plate,'svc100_din_jig_probe_plate_r7g.step'); ex.export(plate,'svc100_din_jig_probe_plate_r7g.stl',tolerance=.05,angularTolerance=.2)
ex.export(top,'svc100_din_jig_press_plate_r7g.step'); ex.export(top,'svc100_din_jig_press_plate_r7g.stl',tolerance=.05,angularTolerance=.2)
asm=cq.Assembly().add(plate,name='probe_plate').add(board,name='board_envelope').add(top,name='press_plate'); asm.save('svc100_din_jig_assembly_r7g.step')
with open('svc100_din_jig_drill_table_r7g.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('probes',len(tp),'support posts',len(posts),'pushers',len(push))
