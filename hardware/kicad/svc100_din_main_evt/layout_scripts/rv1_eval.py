exec(open('rv1_joint2.py').read().split("best=[]")[0])
import sys
for ps,k1,rv2,dx,dy in [(-2.0,-2.75,1.25,0.55,-1.1),(-2.0,-3.0,1.25,0.6,-1.15),(-2.0,-2.75,1.5,0.6,-1.1)]:
    Q=moved({'K1':(0,k1),'RV2':(rv2,0),'RV1':(dx,dy),'PS1':(0,ps)})
    cs={r:bb(r,Q[r],0) for r in ANCH}
    ov=[(a,b) for a,b in itertools.combinations(ANCH,2) if rd(cs[a],cs[b])<0.01 and not Q[a][3] and not Q[b][3]]
    mp=[(r,pnet.get((r,n)),q) for r in ('RV1','K1','RV2','PS1') for n,t,*q in pads(r,*Q[r]) if pnet.get((r,n)) in MAINS]
    op=[(r,pnet.get((r,n)),q) for r in ANCH for n,t,*q in pads(r,*Q[r]) if pnet.get((r,n)) in MAINS]
    m=min((rd(a[2],b[2]),a[0],b[0]) for a in mp for b in op if a[0]!=b[0] and a[1]!=b[1])
    g={r:round(sol('RV1',Q).distance(s),2) for r,s in (('K1',sol('K1',Q)),('RV2',sol('RV2',Q)),('PS1',sol('PS1',Q)),('J1',sol('J1',Q)),('F1',sol('F1',Q)))}
    print((ps,k1,rv2,dx,dy),'overlap',ov,'min MAINS other-class pad gap',round(m[0],2),m[1:],g)
