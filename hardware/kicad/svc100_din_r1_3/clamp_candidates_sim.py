#!/usr/bin/env python3
"""R1.3a clamp-diode evaluation for the five field inputs (DI1-DI4, PULSE).  Evidence class: SIMULATION.
DC operating points with Shockley models FITTED TO THE MAXIMUM VF POINTS READ FROM EACH DATASHEET (25 C).
Reverse leakage is NOT modelled from data (hot IR is not published as numbers for most candidates); instead the
leakage that would cause a false 'contact closed' reading is computed, so it can be compared with data when obtained.
Other models (LED, 1N4148W in series, rail TVS) are ASSUMED. Results are not test results."""
import numpy as np
from scipy.optimize import root
VT=0.02585
def D(v,Is,n): return Is*(np.exp(np.clip(v/(n*VT),-60,60))-1)
def fit(v1,i1,v2,i2):
    n=(v2-v1)/(VT*np.log(i2/i1)); return (i1/np.exp(v1/(n*VT)),n)
C={ # name: (VF fit, VR max, IR data read, source)
 'BAT54WS (R1.3)':      (fit(.32,1e-3,.40,10e-3),30,'2 uA at 25 V (temp. not stated)','Diodes product page; 10 mA point not read, 0.40 V assumed'),
 'PMEG4010BEA':         (fit(.21,1e-3,.27,10e-3),40,'max 20 uA at 10 V, 100 uA at 40 V, 25 C','Nexperia datasheet'),
 'PMEG4010CEA':         (fit(.38,10e-3,.47,100e-3),40,'max 5 uA at 30 V, 8 uA at 40 V (25 C); typ 1 mA / max 8 mA at 40 V, 125 C','Nexperia datasheet'),
 'PMEG6010CEJ':         (fit(.25,1e-3,.31,10e-3),60,'typ 0.8 uA at 5 V, max 50 uA at 60 V, 25 C; hot values graph only','Nexperia datasheet'),
 '1N4148W (reference)': (fit(.715,1e-3,.855,10e-3),100,'nA class (25 C)','Diodes 1N4148W-7-F: VRRM 100 V; VF points assumed from family'),
}
SIG=fit(.715,1e-3,.855,10e-3); LED=(1e-15,1.4); TVS=(1e-9,1.5)
def solve(f,x0,path):
    x=np.array(x0,float)
    for p in path:
        r=root(lambda y:np.array(f(y,p))*1e3,x,method='hybr',options=dict(xtol=1e-13,maxfev=40000)); x=r.x
        assert np.max(np.abs(f(x,p)))<1e-9,(p,f(x,p))
    return x
RF,RS=680,22000
def unpowered(cl,Vt,nin=5,rail_R=1e12):
    """board off, all nin inputs at Vt; returns rail V, clamp node V, clamp current per input"""
    def f(x,Vt):
        v5,s,a,c=x
        i_feed=(v5-s)/RF; id5=D(s-a,*SIG); iled=D(a-c,*LED); ish=(a-c)/RS; ir=(c-Vt)/2200; icl=D(0-c,*cl)
        irail=2*D(-v5,*TVS)+(0-v5)/rail_R
        return [irail-nin*i_feed, i_feed-id5, id5-iled-ish, iled+ish+icl-ir]
    x=solve(f,[0,0,0,0],np.linspace(0,Vt,500)); return x[0],x[3],D(-x[3],*cl)
def powered(cl,Vrail,Vt):
    def f(x,p):
        vr,vt=p; s,a,c=x
        return [(vr-s)/RF-D(s-a,*SIG), D(s-a,*SIG)-D(a-c,*LED)-(a-c)/RS, D(a-c,*LED)+(a-c)/RS+D(-c,*cl)-(c-vt)/2300]
    path=[(v,0) for v in np.linspace(0,Vrail,300)]+[(Vrail,v) for v in np.linspace(0,Vt,300)]
    x=solve(f,[0,0,0],path); s,a,c=x; return D(a-c,*LED),D(-c,*cl),(c-Vt)**2/2200*(2200/2300)**2
def false_trigger(shunt=22000,Vrail=5.125,ctr=2.6,rpu=47000.0,vdd=3.3):
    # R1.3c (RD-15): pull-up and VDD are parameters (were hard-coded 47k / 3.3 V). SUPERSEDED for decisions by input_stage_r13c.py
    # (this function keeps CTR flat and ignores ICEO and GPIO leakage).
    """contact open, board powered: clamp reverse leakage IL pulls current through D55/LED/shunt.
    Returns IL at which GPIO falls below VIH (2.475 V) and below VIL (0.825 V). CTR = rank-B MAX 260 % (worst for false ON)."""
    out={}
    for name,vth in (('VIH',2.475),('VIL',.825)):
        need=(vdd-vth)/rpu/ctr; va=1.4*VT*np.log(need/1e-15+1)   # LED voltage at that LED current
        out[name]=need+va/shunt
    # node C voltage = clamp reverse voltage in this state (rail - D55 - LED at ~uA)
    vc=Vrail-0.45-0.80
    return out,vc
print('# Clamp candidates: simulation results (models fitted to datasheet max VF at 25 C)\n')
print('| Candidate | VR max | Reverse V at TVS clamp 45.4 V (SMF28CA, 4.4 A) | Unpowered, all 5 inputs at -28 V: +5V rail | clamp node | clamp current | Powered 5.125 V, -28 V: LED | Powered 4.18 V, contact closed: LED |')
print('|---|---|---|---|---|---|---|---|')
for k,(cl,vr,ir,src) in C.items():
    v5,vc,icl=unpowered(cl,-28); led,_,_=powered(cl,5.125,-28); led0,_,_=powered(cl,4.18,0)
    print('| %s | %d V | %s | %.3f V | %.3f V | %.1f mA | %.2f mA | %.2f mA |'%(k,vr,'**exceeds VR**' if vr<45.4 else 'margin %.1f V'%(vr-45.4),v5,vc,icl*1e3,led*1e3,led0*1e3))
print('\n| Candidate | Reverse leakage data read |'); print('|---|---|')
for k,(cl,vr,ir,src) in C.items(): print('| %s | %s (%s) |'%(k,ir,src))
print('\n## Leakage that causes a false "closed" reading (contact open, powered, CTR at rank-B max 260 %)')
print('| LED shunt | clamp reverse voltage | IL -> GPIO below VIH (ambiguous) | IL -> GPIO below VIL (false closed) |'); print('|---|---|---|---|')
for sh in (22000,10000,6800,4700):
    o,vc=false_trigger(sh); print('| %.1fk | about %.1f V | %.0f uA | %.0f uA |'%(sh/1e3,vc,o['VIH']*1e6,o['VIL']*1e6))
print('\nRail sensitivity, unpowered, all five inputs at -28 V, rail load 1 Mohm / 100 kohm:')
for k,(cl,vr,ir,src) in C.items():
    print('- %s: %.3f V / %.3f V'%(k,unpowered(cl,-28,5,1e6)[0],unpowered(cl,-28,5,1e5)[0]))

print('\n## Selected stage R1.3a: PMEG6010CEJ clamp, feed 330R, LED shunt 4.7k (R1.3: 680R / 22k)')
cl=C['PMEG6010CEJ'][0]
for RF,RS in ((680,22000),(330,4700)):
    globals().update(RF=RF,RS=RS)
    v5,vc,icl=unpowered(cl,-28); v51,_,_=unpowered(cl,-28,5,1e6)
    lmin,_,_=powered(cl,4.18,0); lmax,_,_=powered(cl,5.125,0); lneg,_,p=powered(cl,5.125,-28)
    o,_=false_trigger(RS)
    print('- feed %dR / shunt %.1fk: LED closed contact %.2f..%.2f mA; -28 V powered LED %.2f mA, series R %.0f mW; unpowered all five at -28 V: rail %.3f V (open) / %.3f V (1 Mohm); false-trigger leakage threshold %.0f uA (VIH) / %.0f uA (VIL)'%(RF,RS/1e3,lmin*1e3,lmax*1e3,lneg*1e3,p*1e3,v5,v51,o['VIH']*1e6,o['VIL']*1e6))
