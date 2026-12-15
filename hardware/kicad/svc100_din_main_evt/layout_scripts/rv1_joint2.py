#!/usr/bin/env python3
"""RD-29 joint search: K1 (dy), RV1 (dx,dy), RV2 (dx) moves for >= 2.0 mm 3D body gaps RV1<->K1/J1/F1/PS1/RV2,
keeping MAINS-to-other-class pad gaps >= 3.3 mm and no courtyard overlap among the anchored parts. SELV parts are re-placed later."""
exec(open('rv1_search.py').read().split("NB={r:")[0])
import itertools
def rd(a,b): return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def moved(mv):
    Q=dict(P)
    for r,(dx,dy) in mv.items(): x,y,a,b=Q[r]; Q[r]=(x+dx,y-dy,a,b)   # dx,dy in board coords (Y up)
    return Q
BOD={r:body(FPN[r]) for r in ('K1','J1','F1','PS1','RV2','RV1')}
def sol(r,Q): return BOD[r].rotate((0,0,0),(0,0,1),Q[r][2]).translate((Q[r][0]-100,82.5-Q[r][1],ZT)).val()
FIX={r:sol(r,P) for r in ('J1','F1')}
ANCH=[r for r in P if r in ('J1','F1','F2','PS1','K1','K2','K3','K4','RV1','RV2','RV3','RV4','RV5','C1')]
best=[]
for ps in (0,-0.5,-1.0,-1.5,-2.0):
  PSs=sol('PS1',moved({'PS1':(0,ps)}))
  for k1 in (-1.5,-2.0,-2.5):
    K1s=sol('K1',moved({'K1':(0,k1)}))
    for rv2 in (0,0.5,1.0):
        R2s=sol('RV2',moved({'RV2':(rv2,0)}))
        for dx in (0,0.5,1.0):
            for dy in (-1.0,-0.75,-0.5,-0.25):
                Q=moved({'K1':(0,k1),'RV2':(rv2,0),'RV1':(dx,dy),'PS1':(0,ps)})
                cs={r:bb(r,Q[r],0) for r in ANCH}
                if any(rd(cs[a],cs[b])<0.01 for a,b in itertools.combinations(ANCH,2) if not Q[a][3] and not Q[b][3]): continue
                mp=[(r,pnet.get((r,n)),q) for r in ('RV1','K1','RV2') for n,t,*q in pads(r,*Q[r]) if pnet.get((r,n)) in MAINS]
                op=[(r,pnet.get((r,n)),q) for r in ANCH for n,t,*q in pads(r,*Q[r]) if pnet.get((r,n)) in MAINS]
                if any(rd(a[2],b[2])<3.3 for a in mp for b in op if a[0]!=b[0] and a[1]!=b[1]): continue
                rv=sol('RV1',Q); g={'K1':rv.distance(K1s),'RV2':rv.distance(R2s),'PS1':rv.distance(PSs),**{r:rv.distance(v) for r,v in FIX.items()}}
                best.append((round(min(g.values()),2),ps,k1,rv2,dx,dy,{k:round(v,2) for k,v in g.items()}))
best.sort(key=lambda t:(-t[0],abs(t[1])+abs(t[2])+abs(t[3])))
for x in best[:10]: print(x)
json.dump(best[:30],open('rv1_joint.json','w'))
