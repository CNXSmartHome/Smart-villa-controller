"""RD-28: candidate J6 positions using only the anchored parts: outside the DI band above J3, top side, >= 12 mm from every
MAINS pad (HMI harness margin), scored by distance to the HMI header drop point (HJ = board (-3.5, 6.5))."""
import json,math
exec(open('place_evt.py').read().split('# ---------------- group seeds')[0])
_j3=[q for n,t,*q in pads('J3',*pos['J3'])]
DIZONE=(min(q[0] for q in _j3)-3,min(q[1] for q in _j3)-14,max(q[2] for q in _j3)+3,min(q[1] for q in _j3)-0.5)
O=np.array(occT); HJ=K(-3.5,6.5); out=[]
for a in (0,90,180,270):
    for X in np.arange(52,148,0.5):
        for Y in np.arange(42,123,0.5):
            q=fits('J6',X,Y,a,False,O)
            if not q: continue
            pp=np.array([p[2:] for p in pads('J6',X,Y,a)])
            d=min(math.hypot(max(m[0]-p[2],p[0]-m[2],0),max(m[1]-p[3],p[1]-m[3],0)) for m in MPA for p in pp)
            if d<12: continue
            out.append((round(math.hypot(X-HJ[0],Y-HJ[1]),1),round(d,1),X,Y,a))
out.sort(); print(len(out)); [print(o, 'board (%.1f,%.1f)'%(o[2]-CX,CY-o[3])) for o in out[:12]]
