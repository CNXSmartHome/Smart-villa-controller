#!/usr/bin/env python3
"""RD-141 USB differential impedance on JLC06161H-3313 inner layer L3 (In2): asymmetric stripline.
Reference planes: L4 (+3V3 plane, AC ground) 0.1088 mm below through 2116 prepreg Er 4.16 (trace embedded in the
prepreg), L2 (GND) above through 0.55 mm core Er 4.41 (+ the 0.0152 mm L3 copper). Trace 0.5 oz (0.0152 mm).
Same FD method/grid as fd_mask.py (4 um), planes as Dirichlet top/bottom, side walls far."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, sys
E0=8.854e-12; C0L=299792458.0
HB,T,HC,ERP,ERC=0.1088,0.0152,0.55,4.16,4.41
def solve(W,S,uni=False,d=0.004):
    Ly=HB+T+HC; Lx=max(3.0,2*W+S+10*HB+4*HC)
    nx=int(Lx/d)+1; ny=int(round(Ly/d))+1; d_y=Ly/(ny-1)
    x=np.arange(nx)*d-Lx/2; y=np.arange(ny)*d_y
    eps=np.where(y[:,None]<=HB+T+1e-12,ERP,ERC)*np.ones((1,nx))
    if uni: eps[:]=1.0
    V=np.full((ny,nx),np.nan); V[0,:]=0; V[-1,:]=0; V[:,0]=0; V[:,-1]=0
    ty=(y>=HB-1e-9)&(y<=HB+T+1e-9)
    tr=[(-S/2-W,-S/2,1.0),(S/2,S/2+W,-1.0)]
    for a,b,v in tr:
        tx=(x>=a-1e-12)&(x<=b+1e-12); V[np.ix_(ty,tx)]=v
    fixed=~np.isnan(V); idx=-np.ones((ny,nx),int); free=np.argwhere(~fixed); idx[~fixed]=np.arange(len(free))
    cx=(d_y/d); cy=(d/d_y)   # anisotropic grid weights
    ee=lambda j1,i1,j2,i2:0.5*(eps[j1,i1]+eps[j2,i2])
    rows=[];cols=[];vals=[];rhs=np.zeros(len(free))
    for k,(j,i) in enumerate(free):
        s=0
        for dj,di,w in ((1,0,cy),(-1,0,cy),(0,1,cx),(0,-1,cx)):
            jj,ii=j+dj,i+di; e=ee(j,i,jj,ii)*w; s+=e
            if fixed[jj,ii]: rhs[k]+=e*V[jj,ii]
            else: rows.append(k);cols.append(idx[jj,ii]);vals.append(-e)
        rows.append(k);cols.append(k);vals.append(s)
    A=sp.csr_matrix((vals,(rows,cols)),shape=(len(free),len(free)))
    sol=spl.spsolve(A,rhs); P=V.copy(); P[~fixed]=sol
    a,b,_=tr[0]; i0=np.searchsorted(x,a)-3; i1=np.searchsorted(x,b)+3; j0=np.searchsorted(y,HB)-3; j1=np.searchsorted(y,HB+T)+3
    q=0
    for i in range(i0,i1):
        q+=ee(j1,i,j1+1,i)*cy*(P[j1,i]-P[j1+1,i]); q+=ee(j0,i,j0-1,i)*cy*(P[j0,i]-P[j0-1,i])
    for j in range(j0,j1):
        q+=ee(j,i0,j,i0-1)*cx*(P[j,i0]-P[j,i0-1]); q+=ee(j,i1,j,i1+1)*cx*(P[j,i1]-P[j,i1+1])
    return q*E0
def zd(W,S):
    C=solve(W,S); Ca=solve(W,S,True); return 2/(C0L*np.sqrt(C*Ca))
for W,S in [(float(a),float(b)) for a,b in (x.split('/') for x in sys.argv[1:])]:
    print('JLC06161H-3313 L3(In2) stripline W %.3f S %.3f | Zdiff %.1f ohm'%(W,S,zd(W,S))); sys.stdout.flush()
