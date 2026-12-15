#!/usr/bin/env python3
"""SVC-100 DIN EVT-R2 - router for the MAINS nets only (grid Dijkstra, 0.25 mm). Width 1.0 mm.
RD-31: outer layers preferred; inner layers only where the two-layer route fails (cost x4). Run with LAYERS=FB to reproduce the outer-only attempt.
Clearances: other MAINS nets 3.2 mm (+0.1), non-MAINS copper 8.5 mm (+0.2), board edge 1.0 mm (+0.1),
mounting-hole edge 8.5 mm (+0.2, RD-27: screw shank = accessible metal). Output: mains_tracks.json"""
import json,math,heapq,os,numpy as np
from scipy import ndimage
os.chdir(os.path.dirname(os.path.abspath(__file__))); src=open('place_evt.py').read().split('# ---------------- group seeds')[0]; exec(src)
P={k:tuple(v) for k,v in json.load(open('positions_evt.json')).items()}
G=0.25; WID=1.0; X0,Y0=CX-W/2,CY-H/2; NX,NY=int(W/G)+1,int(H/G)+1
def cells_rect(q):
    i0,i1=int(math.floor((q[0]-X0)/G)),int(math.ceil((q[2]-X0)/G)); j0,j1=int(math.floor((q[1]-Y0)/G)),int(math.ceil((q[3]-Y0)/G))
    return max(i0,0),min(i1,NX-1),max(j0,0),min(j1,NY-1)
PADS={'F':[],'B':[],'1':[],'2':[]}   # (net, rect, tht); '1','2' = In1.Cu, In2.Cu
for r,p in P.items():
    for num,typ,*q in pads(r,*p):
        n=pnet.get((r,num),'')
        if n=='' : n='np:'+r+num
        if typ!='smd':
            for L in 'FB12': PADS[L].append((n,q,True))
        else: PADS['B' if p[3] else 'F'].append((n,q,False))
def mask(layer,pred,extra=()):
    m=np.zeros((NX,NY),bool)
    for n,q,t in PADS[layer]:
        if pred(n):
            i0,i1,j0,j1=cells_rect(q); m[i0:i1+1,j0:j1+1]=True
    for n,lay,pts in extra:
        if lay==layer and pred(n):
            for (a,b),(c,d) in zip(pts,pts[1:]):
                L=max(abs(c-a),abs(d-b)); k=max(int(L/G*2),1)
                for s in np.linspace(0,1,k+1):
                    x,y=a+(c-a)*s,b+(d-b)*s; i0,i1,j0,j1=cells_rect((x-WID/2,y-WID/2,x+WID/2,y+WID/2)); m[i0:i1+1,j0:j1+1]=True
    return m
def edt(m): return ndimage.distance_transform_edt(~m)*G if m.any() else np.full(m.shape,1e9)
xs=X0+np.arange(NX)*G; ys=Y0+np.arange(NY)*G
XX,YY=np.meshgrid(xs,ys,indexing='ij')
static=np.zeros((NX,NY),bool)
static|=(XX<X0+1.1+WID/2)|(XX>X0+W-1.1-WID/2)|(YY<Y0+1.1+WID/2)|(YY>Y0+H-1.1-WID/2)
for hx,hy in holesK: static|=np.hypot(XX-hx,YY-hy)<1.6+8.7+WID/2
import sys
NETS=sys.argv[1].split(',') if len(sys.argv)>1 else ['OUT2','OUT1','OUT3','OUT4','AC_N','COM','COM_F','AC_L','AC_LF']
SPACER={'unconnected-(J1-Pad6)','unconnected-(J1-Pad8)'}
routed=[]; report=[]
nb=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)]
def dmap(rects,segs,limit):
    D=np.full((NX,NY),1e9)
    for q in rects:
        i0,i1,j0,j1=cells_rect((q[0]-limit,q[1]-limit,q[2]+limit,q[3]+limit))
        x=XX[i0:i1+1,j0:j1+1]; y=YY[i0:i1+1,j0:j1+1]
        d=np.hypot(np.maximum(np.maximum(q[0]-x,x-q[2]),0),np.maximum(np.maximum(q[1]-y,y-q[3]),0))
        D[i0:i1+1,j0:j1+1]=np.minimum(D[i0:i1+1,j0:j1+1],d)
    for (a,b),(c,e),w in segs:
        i0,i1,j0,j1=cells_rect((min(a,c)-limit-w,min(b,e)-limit-w,max(a,c)+limit+w,max(b,e)+limit+w))
        x=XX[i0:i1+1,j0:j1+1]; y=YY[i0:i1+1,j0:j1+1]; vx,vy=c-a,e-b; L2=vx*vx+vy*vy or 1e-9
        t=np.clip(((x-a)*vx+(y-b)*vy)/L2,0,1); d=np.hypot(x-a-t*vx,y-b-t*vy)-w/2
        D[i0:i1+1,j0:j1+1]=np.minimum(D[i0:i1+1,j0:j1+1],np.maximum(d,0))
    return D
def cost_maps(net,layer):
    selv=[q for n,q,t in PADS[layer] if n not in MAINS and n not in SPACER and not n.startswith('np:')]
    oth=[q for n,q,t in PADS[layer] if (n in MAINS or n in SPACER) and n!=net]
    segs=[(p,q2,WID) for nn,lay,pts in routed if nn!=net and lay==layer for p,q2 in zip(pts,pts[1:])]
    segs+=[((x,y),(x,y),1.2) for nn,x,y in VIAS if nn!=net]
    return static|(dmap(selv,[],9.5)<8.7+WID/2)|(dmap(oth,segs,4.8)<OTHER+WID/2)
def dijkstra(blocked,src,tgt):
    dist=np.full((NX,NY),np.inf); prev={}; h=[]
    for i,j in zip(*np.nonzero(src)): dist[i,j]=0; heapq.heappush(h,(0,i,j))
    while h:
        d,i,j=heapq.heappop(h)
        if d>dist[i,j]: continue
        if tgt[i,j]>=0:
            path=[(i,j)]
            while path[-1] in prev: path.append(prev[path[-1]])
            return tgt[i,j],path[::-1]
        for di,dj,c in nb:
            a,b=i+di,j+dj
            if 0<=a<NX and 0<=b<NY and (not blocked[a,b] or tgt[a,b]>=0 or src[a,b]):
                nd=d+c
                if nd<dist[a,b]: dist[a,b]=nd; prev[(a,b)]=(i,j); heapq.heappush(h,(nd,a,b))
    return None,None
OTHER=float(os.environ.get('OTHER','3.55'))   # EVT-R3: different-MAINS-net routing target (edge to edge), default 3.3 mm
VIAS=[]
LAY=os.environ.get('LAYERS','FB')   # RD-31 result: outer-only routing failed (OUT2/OUT3 cannot pass the MOV row on two layers, see EVT-R2 report); inner layers allowed at 4x cost so they are used only where needed
# RD-31 two-layer topology: horizontal buses (AC_N to the MOV row, COM to F2) prefer B.Cu, the OUT verticals prefer F.Cu
LC={'AC_N':{'F':3.0},'COM':{'F':3.0},**{'OUT%d'%i:{'B':3.0} for i in range(1,5)}}
def route(net):
    allp=[]
    for L in 'FB':
        for n,q,t in PADS[L]:
            if n==net and not any(q==x[0] for x in allp): allp.append((q,t,L))
    if len(allp)<2: return False,'less than 2 pads'
    comp=[allp[0]]; pending=allp[1:]; n=0
    while pending:
        blk=np.stack([cost_maps(net,L) for L in LAY]); viaok=(blk.sum(0)==0)
        src=np.zeros((len(LAY),NX,NY),bool); tgt=np.zeros((len(LAY),NX,NY),int)-1
        for li,L in enumerate(LAY):
            for q,t,LL in comp:
                if t or LL==L: i0,i1,j0,j1=cells_rect(q); src[li,i0:i1+1,j0:j1+1]=True
            for nn,lay,pts in routed:
                if nn==net and lay==L:
                    for a,b in pts: src[li,int(round((a-X0)/G)),int(round((b-Y0)/G))]=True
            for k,(q,t,LL) in enumerate(pending):
                if t or LL==L: i0,i1,j0,j1=cells_rect(q); tgt[li,i0:i1+1,j0:j1+1]=k
        dist={}; prev={}; h=[]
        for l,i,j in zip(*np.nonzero(src)): dist[(l,i,j)]=0; heapq.heappush(h,(0,l,i,j))
        hit=None
        while h:
            d,l,i,j=heapq.heappop(h)
            if d>dist.get((l,i,j),1e18): continue
            if tgt[l,i,j]>=0: hit=(l,i,j); break
            moves=[(l,i+di,j+dj,c*LC.get(net,{}).get(LAY[l],1.0)*(4.0 if LAY[l] in '12' else 1.0)) for di,dj,c in nb]
            if viaok[i,j]: moves+=[(m,i,j,24.0) for m in range(len(LAY)) if m!=l]
            for m,a,b,c in moves:
                if 0<=a<NX and 0<=b<NY and (not blk[m,a,b] or tgt[m,a,b]>=0 or src[m,a,b]):
                    nd=d+c
                    if nd<dist.get((m,a,b),1e18): dist[(m,a,b)]=nd; prev[(m,a,b)]=(l,i,j); heapq.heappush(h,(nd,m,a,b))
        if not hit: return False,'%d pad(s) unreachable: %s'%(len(pending),[[round(v,1) for v in p[0]] for p in pending])
        path=[hit]
        while path[-1] in prev: path.append(prev[path[-1]])
        path=path[::-1]
        seg=[path[0]]
        for st in path[1:]:
            if st[0]!=seg[-1][0]:
                VIAS.append((net,X0+st[1]*G,Y0+st[2]*G))
                routed.append((net,LAY[seg[-1][0]],simp(seg))); seg=[st]
            else: seg.append(st)
        routed.append((net,LAY[seg[-1][0]],simp(seg)))
        comp.append(pending.pop(tgt[hit])); n+=1
    return True,'%d connections'%n
def simp(seg):
    pts=[(X0+i*G,Y0+j*G) for l,i,j in seg]
    if len(pts)==1: return pts*2
    sm=[pts[0]]
    for a,b in zip(pts[1:],pts[2:]+[None]):
        if b is None or (a[0]-sm[-1][0])*(b[1]-a[1])!=(a[1]-sm[-1][1])*(b[0]-a[0]): sm.append(a)
    return sm
for net in NETS:
    ok,msg=route(net); report.append((net,ok,msg)); print(net,ok,msg)
json.dump(dict(tracks=[dict(net=n,layer=l,pts=p) for n,l,p in routed],vias=VIAS),open('mains_tracks.json','w'))
json.dump(report,open('mains_route_report.json','w'))
