#!/usr/bin/env python3
"""DC operating-point simulation (Shockley diode models, scipy) of one field input with the board UNPOWERED and a
negative voltage on the terminal. Compares the R1.2 input stage with the R1.3 stage. Diode parameters are ASSUMED
(typical SPICE-like values, not from the manufacturers' models) -> evidence class 'Simulation (assumed models)'."""
import numpy as np
from scipy.optimize import root
VT=0.02585
def D(v,Is,n): return Is*(np.exp(np.clip(v/(n*VT),-60,60))-1)
P=dict(sig=(2.5e-9,1.75),   # 1N4148W-like
       sch=(1e-7,1.05),     # BAT54WS-like: VF 0.31 V at 10 mA (datasheet max 0.40 V)
       led=(1e-15,1.4),     # IR LED in LTV-817: VF 1.09 V at 10 mA
       tvs=(1e-9,1.5))      # SMAJ5.0A forward (rail clamp D3/D36 in parallel x2)
def solve(f,x0,vts):
    # continuation from 0 V down to the target terminal voltage, residuals scaled to mA
    x=np.array(x0,float)
    for v in vts:
        r=root(lambda y:np.array(f(y,v))*1e3,x,method='hybr',options=dict(xtol=1e-13,maxfev=20000)); x=r.x
        assert np.max(np.abs(np.array(f(x,v))))<1e-9, (v,f(x,v))
    return x
def r12(Vt,rail_R=1e12,k=1.0):
    def f(x,Vt):
        v5,s,a=x
        i111=(v5-s)/2200; id55=D(s-a,*P['sig']); iled=D(a-Vt,*P['led']); i113=(a-Vt)/22000
        irail=2*D(0-v5,*P['tvs'])+(0-v5)/rail_R
        return [irail-i111, i111-id55, id55-iled-i113]
    x=solve(f,[0,0,0],np.linspace(0,Vt,400)); v5,s,a=x; return dict(V5=v5,I=(v5-s)/2200)
def r13(Vt,rail_R=1e12,k=1.0):
    Is,n=P['sch']; Is*=k
    def f(x,Vt):
        v5,s,a,c=x
        i111=(v5-s)/680; id55=D(s-a,*P['sig']); iled=D(a-c,*P['led']); i113=(a-c)/22000
        i114=(c-Vt)/2200; icl=D(0-c,Is,n); irail=2*D(0-v5,*P['tvs'])+(0-v5)/rail_R
        return [irail-i111, i111-id55, id55-iled-i113, iled+i113+icl-i114]
    x=solve(f,[0,0,0,0],np.linspace(0,Vt,400)); v5,s,a,c=x; return dict(V5=v5,C=c,Irail=(v5-s)/680,Iclamp=D(-c,Is,n),I114=(c-Vt)/2200)
print('Board unpowered, terminal driven negative, rail loads open (worst case)')
print('| Terminal | R1.2: +5V rail | R1.2: current out of rail | R1.3: +5V rail | R1.3: clamp node | R1.3: current out of rail | R1.3: clamp current | R1.3 with clamp Is/10 (higher VF): +5V rail |')
print('|---|---|---|---|---|---|---|---|')
for vt in (-5,-12,-24,-28):
    a=r12(vt); b=r13(vt); c=r13(vt,k=0.1)
    print('| %d V | %.3f V | %.2f mA | %.4f V | %.3f V | %.3f uA | %.2f mA | %.4f V |'%(vt,a['V5'],a['I']*1e3,b['V5'],b['C'],b['Irail']*1e6,b['Iclamp']*1e3,c['V5']))
print('\nSame, R1.3 stage, with a resistive load on the unpowered +5V rail (the real rail has the buck, U8 and the four other inputs on it)')
print('| Terminal | rail load 10 Mohm | 1 Mohm | 100 kohm |'); print('|---|---|---|---|')
for vt in (-12,-28): print('| %d V | %.4f V | %.4f V | %.4f V |'%(vt,r13(vt,1e7)['V5'],r13(vt,1e6)['V5'],r13(vt,1e5)['V5']))
def powered(Vrail,Vt,Rc=100):
    def g(x,vr):
        return f(x,0.0,vr)
    def f(x,Vt,Vrail=Vrail):
        s,a,c=x
        i111=(Vrail-s)/680; id55=D(s-a,*P['sig']); iled=D(a-c,*P['led']); i113=(a-c)/22000; i114=(c-Vt)/(2200+Rc); icl=D(0-c,*P['sch'])
        return [i111-id55, id55-iled-i113, iled+i113+icl-i114]
    x=solve(g,[0,0,0],np.linspace(0,Vrail,400)); x=solve(lambda y,v:f(y,v),x,np.linspace(0,Vt,400)); s,a,c=x
    return D(a-c,*P['led']),(c-Vt)**2/(2200+Rc)*2200/(2200+Rc), D(-c,*P['sch'])
print('\nBoard powered (+5V = 4.18 V minimum / 5.125 V maximum), contact 100 ohm')
print('| Rail | Terminal | LED current | R114 power | clamp current |'); print('|---|---|---|---|---|')
for vr in (4.18,5.125):
    for vt in (0,-28):
        i,p,c=powered(vr,vt); print('| %.2f V | %d V | %.2f mA | %.0f mW | %.2f mA |'%(vr,vt,i*1e3,p*1e3,c*1e3))
