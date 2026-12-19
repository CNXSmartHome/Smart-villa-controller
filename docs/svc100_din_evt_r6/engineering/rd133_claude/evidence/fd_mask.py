#!/usr/bin/env python3
"""RD-134 USB impedance on JLC06161H-3313 (JLCPCB template API, 2026-12-19): L1 1 oz (0.035 mm) over 3313 prepreg
0.0994 mm Er 4.1 to L2 GND (identical L6/L5). R6 FD solver extended with a solder-mask layer: LPI mask Er 3.8,
thickness tm above the laminate and over the traces (mask fills the gap between the pair up to T+tm).
Bare (tm=0) and masked (tm=0.015 / 0.025 mm) results are both reported. Grid 4 um."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, sys
E0=8.854e-12; C0L=299792458.0
def solve(W,S,H,T,er,erm,tm,single=False,d=0.004):
    Lx=max(3.0,2*W+S+12*H); Ly=14*H+T+tm
    nx=int(Lx/d)+1; ny=int(Ly/d)+1
    x=np.arange(nx)*d-Lx/2; y=np.arange(ny)*d
    eps=np.ones((ny,nx)); eps[y<=H+1e-12,:]=er
    if tm>0: eps[(y>H+1e-12)&(y<=H+T+tm+1e-12),:]=erm
    V=np.full((ny,nx),np.nan); V[0,:]=0; V[-1,:]=0; V[:,0]=0; V[:,-1]=0
    ty=(y>=H-1e-12)&(y<=H+T+1e-12)
    tr=[(-W/2,W/2,1.0)] if single else [(-S/2-W,-S/2,1.0),(S/2,S/2+W,-1.0)]
    for a,b,v in tr:
        tx=(x>=a-1e-12)&(x<=b+1e-12); V[np.ix_(ty,tx)]=v
    fixed=~np.isnan(V); idx=-np.ones((ny,nx),int); free=np.argwhere(~fixed); idx[~fixed]=np.arange(len(free))
    ee=lambda j1,i1,j2,i2:0.5*(eps[j1,i1]+eps[j2,i2])
    rows=[];cols=[];vals=[];rhs=np.zeros(len(free))
    for k,(j,i) in enumerate(free):
        s=0
        for dj,di in ((1,0),(-1,0),(0,1),(0,-1)):
            jj,ii=j+dj,i+di; e=ee(j,i,jj,ii); s+=e
            if fixed[jj,ii]: rhs[k]+=e*V[jj,ii]
            else: rows.append(k);cols.append(idx[jj,ii]);vals.append(-e)
        rows.append(k);cols.append(k);vals.append(s)
    A=sp.csr_matrix((vals,(rows,cols)),shape=(len(free),len(free)))
    sol=spl.spsolve(A,rhs); P=V.copy(); P[~fixed]=sol
    a,b,_=tr[0]; i0=np.searchsorted(x,a)-3; i1=np.searchsorted(x,b)+3; j0=np.searchsorted(y,H)-3; j1=np.searchsorted(y,H+T)+3
    q=0
    for i in range(i0,i1):
        q+=ee(j1,i,j1+1,i)*(P[j1,i]-P[j1+1,i]); q+=ee(j0,i,j0-1,i)*(P[j0,i]-P[j0-1,i])
    for j in range(j0,j1):
        q+=ee(j,i0,j,i0-1)*(P[j,i0]-P[j,i0-1]); q+=ee(j,i1,j,i1+1)*(P[j,i1]-P[j,i1+1])
    return q*E0
def zd(W,S,H,T,er,erm,tm):
    C=solve(W,S,H,T,er,erm,tm); Ca=solve(W,S,H,T,1.0,1.0,tm)
    return 2/(C0L*np.sqrt(C*Ca))
H,T,ER=0.0994,0.035,4.1
for W,S in [(0.18,0.20),(0.20,0.20),(0.22,0.20),(0.20,0.18),(0.22,0.22)]:
    r=[zd(W,S,H,T,ER,3.8,tm) for tm in (0.0,0.015,0.025)]
    print('JLC06161H-3313 L1/L2 W %.2f S %.2f | bare %.1f | mask 15um %.1f | mask 25um %.1f ohm'%(W,S,*r)); sys.stdout.flush()
