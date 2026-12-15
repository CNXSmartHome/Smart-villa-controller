#!/usr/bin/env python3
"""EVT-R6 RD-56: 2-D electrostatic finite-difference solver for an edge-coupled microstrip pair (odd mode).
Geometry: GND plane (In1) at y=0, prepreg H, two traces W x T separated by S on top, air above, no solder mask
(solder mask typically lowers Zdiff by a few ohm -> result is conservative-high). Zdiff = 2*Zodd,
Zodd = 1/(c*sqrt(C*C0)) with C (dielectric) and C0 (air) per unit length of one trace in odd mode.
Validation: single microstrip W=0.35, H=0.2104, Er 4.4 is compared with the closed form (should be ~50 ohm)."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, sys
E0=8.854e-12; C0L=299792458.0
def solve(W,S,H,T,er,odd=True,single=False,d=0.005):
    Lx=max(3.0,2*W+S+10*H); Ly=12*H+T
    nx=int(Lx/d)+1; ny=int(Ly/d)+1
    x=np.arange(nx)*d-Lx/2; y=np.arange(ny)*d
    eps=np.ones((ny,nx)); eps[y<=H+1e-12,:]=er
    V=np.full((ny,nx),np.nan)  # fixed potentials
    V[0,:]=0; V[-1,:]=0; V[:,0]=0; V[:,-1]=0
    ty=(y>=H-1e-12)&(y<=H+T+1e-12)
    if single: tr=[(-W/2,W/2,1.0)]
    else: tr=[(-S/2-W,-S/2,1.0),(S/2,S/2+W,-1.0 if odd else 1.0)]
    for a,b,v in tr:
        tx=(x>=a-1e-12)&(x<=b+1e-12); V[np.ix_(ty,tx)]=v
    fixed=~np.isnan(V); idx=-np.ones((ny,nx),int); free=np.argwhere(~fixed); idx[~fixed]=np.arange(len(free))
    # face permittivities (average of cells)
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
    # charge on trace 1: flux through a contour 2 cells around it
    a,b,_=tr[0]; i0=np.searchsorted(x,a)-3; i1=np.searchsorted(x,b)+3; j0=np.searchsorted(y,H)-3; j1=np.searchsorted(y,H+T)+3
    q=0
    for i in range(i0,i1):
        q+=ee(j1,i,j1+1,i)*(P[j1,i]-P[j1+1,i]); q+=ee(j0,i,j0-1,i)*(P[j0,i]-P[j0-1,i])
    for j in range(j0,j1):
        q+=ee(j,i0,j,i0-1)*(P[j,i0]-P[j,i0-1]); q+=ee(j,i1,j,i1+1)*(P[j,i1]-P[j,i1+1])
    return q*E0  # C per metre for 1 V on trace 1 (grid spacing cancels in 2-D)
def z(W,S,H,T,er,single=False):
    C=solve(W,S,H,T,er,single=single); Ca=solve(W,S,H,T,1.0,single=single)
    return 1/(C0L*np.sqrt(C*Ca))
H,T=0.2104,0.035
print('validation single 0.35 mm Er4.4: Z0 = %.1f ohm'%z(0.35,0,H,T,4.4,single=True))
for er in (4.4,4.6):
    for W,S in [(0.15,0.15),(0.18,0.15),(0.20,0.15),(0.20,0.20),(0.22,0.20),(0.25,0.20)]:
        zo=z(W,S,H,T,er); print('Er %.1f W %.2f S %.2f  Zodd %.1f  Zdiff %.1f'%(er,W,S,zo,2*zo)); sys.stdout.flush()
