#!/usr/bin/env python3
"""SVC-100 DIN R1.3c - input stage analysis for the three pull-up assembly options (RD-15, RD-16).
Replaces clamp_candidates_sim.false_trigger() (47k hard-coded) and input_margin_r13b.py (2.2k and cable fixed).
Every input value carries a class: D = datasheet table (guaranteed), G = datasheet graph (typical, NOT guaranteed),
A = assumption, M = measured limit (none yet; EVT-06/06c/06g will supply them), C = calculation.
Run: python3 input_stage_r13c.py > input_stage_r13c.txt"""
import itertools, math, numpy as np
from scipy.optimize import root
P=print
# ------------------------------------------------------------------ parameters
OPT={'A':(47e3,100e-9),'B':(68e3,68e-9),'C':(100e3,47e-9)}           # pull-up / filter C (RD-15)
TOL_R=0.01                                                          # A: all resistors 1 % (BOM)
TOL_C=(0.85,1.10)                                                   # A: X7R +/-10 % and -5 % DC-bias/ageing at 3.3 V
RF,RS,RSER=330.0,4700.0,2200.0                                      # R1.3a values (RD-09 EVT candidates)
REXT=(0.1,200.0)                                                    # A: field cable 2 x 100 m 0.5 mm2 = 7.2 ohm (C) + contact resistance up to 190 ohm
V5=(4.18,5.125)                                                     # C: +5V range, R1.3 POWER-BUDGET (USB diagnostic minimum .. PSU maximum)
VDD=(3.20,3.40)                                                     # A: +3V3 window for the margin calculation
VIH_K,VIL_K,IGPIO=0.75,0.25,50e-9                                   # D: ESP32 VIH 0.75 VDD, VIL 0.25 VDD, IIH/IIL 50 nA (25 C); A: same at temperature, internal pulls disabled by firmware
TEMPS=(-10,25,70,85)
CTR_MIN,CTR_MAX=1.30,2.60                                           # D: LTV-817S rank B at IF 5 mA, VCE 5 V, 25 C
NCTR_IF=((0.1,0.5,1,5,10),(0.03,0.15,0.27,1.0,1.1))                 # G: Lite-On Rev.U Fig.5 (typical)
NCTR_T=((-10,25,70,85),(0.97,1.0,0.78,0.65))                        # G: Fig.7 (typical)
SPREAD_LO,SPREAD_HI=0.7,1.5                                         # A: unit-to-unit spread of the typical curves
AGE=0.5                                                             # A: end-of-life CTR factor (no Lite-On number)
ICEO_TYP={-10:2e-10,25:1.3e-9,70:1.0e-7,85:4.3e-7}                  # G: Fig.9 at VCE 20 V (typical)
ICEO_MAX={T:100e-9*ICEO_TYP[T]/ICEO_TYP[25] if T>25 else 100e-9 for T in TEMPS}  # A: 100 nA max (D, 25 C) scaled with the Fig.9 slope
CL_LEAK_TYP={-10:0.1e-6,25:1.0e-6,70:30e-6,85:65e-6}                # G: PMEG6010CEJ Fig.2 at 4-5 V (85 C value re-read in R1.3b)
CL_MAXFAC=50/11                                                     # A: max/typ ratio taken from the 25 C, 60 V table values (50 / 11 uA)
TVS_LEAK={-10:1e-6,25:1e-6,70:5e-6,85:10e-6}                        # D: SMF28CA IR 1 uA at 28 V, 25 C; A: hot values; real bias is only about 4 V
VT=lambda T:8.617e-5*(T+273.15)
def dmodel(v1,i1,v2,i2,tc):                                         # fitted Shockley model with VF temperature coefficient tc (V/K)
    n=(v2-v1)/(VT(25)*math.log(i2/i1))
    def I(v,T):
        vref=v1+tc*(T-25); Is=i1/math.exp(vref/(n*VT(T)))
        return Is*(np.exp(np.clip(v/(n*VT(T)),-80,80))-1)
    return I
SIG=dmodel(0.715,1e-3,0.855,10e-3,-2.0e-3)                          # D(VF max 25 C) 1N4148W; A: tc
LED=dmodel(1.08,1e-3,1.20,10e-3,-2.0e-3)                            # G: LTV-8X7 Fig.4 25 C curve; G: about -2 mV/K
SCH=dmodel(0.25,1e-3,0.31,10e-3,-1.0e-3)                            # D: PMEG6010CEJ VF max 1/10 mA 25 C; A: tc
RAIL=dmodel(0.60,1e-3,0.75,100e-3,-2.0e-3)                          # A: SMAJ5.0A (D36) forward + buck body diodes on +5V
def nctr(i,T): return 10**np.interp(math.log10(max(i,1e-7)*1e3),np.log10(NCTR_IF[0]),np.log10(NCTR_IF[1]))*np.interp(T,*NCTR_T)
# ------------------------------------------------------------------ circuit solver (one input, powered)
def solve(v5,rf,rs,rser,rext,vext,T,ileak):
    def f(x):
        s,a,c,t=x
        i1=(v5-s)/rf; i2=SIG(s-a,T); il=LED(a-c,T)+(a-c)/rs
        icl=ileak*math.tanh(c/0.05)-SCH(-c,T)                       # reverse leakage when C>0, forward clamp when C<0
        iser=(c-t)/rser; iext=(t-vext)/rext if rext<1e11 else 0.0
        return [(i1-i2)*1e3,(i2-il)*1e3,(il-icl-iser)*1e3,(iser-iext)*1e3]
    x=np.zeros(4); full=(v5,vext)
    for k in np.linspace(0,1,121):
        v5,vext=full[0]*min(1,2*k),full[1]*max(0,2*k-1)
        r=root(f,x,method='hybr')
        if max(abs(np.array(f(r.x))))>1e-6: r=root(f,x,method='lm')
        x=r.x
    v5,vext=full
    assert max(abs(np.array(f(x))))<1e-6,(v5,rf,rs,rser,rext,vext,T)
    s,a,c,t=x; return dict(iled=float(LED(a-c,T)),ishunt=(a-c)/rs,icontact=(t-vext)/rext if rext<1e11 else 0.0,ifeed=(v5-s)/rf,vc=c,vac=a-c)
def corners(on=True):
    for v5,kf,ks,kr,rext in itertools.product(V5,(1-TOL_R,1+TOL_R),(1-TOL_R,1+TOL_R),(1-TOL_R,1+TOL_R),REXT if on else (1e12,)):
        yield v5,RF*kf,RS*ks,RSER*kr,rext
# ------------------------------------------------------------------ 1. ON state currents (all corners incl. 2.2k and cable)
P('# SVC-100 DIN R1.3c - input stage, three pull-up options\n')
P('Classes: D datasheet table, G datasheet graph (typical), A assumption, C calculation. No measured (M) limits exist yet.\n')
P('## 1. Closed contact: LED and wetting current over all corners (S/C)')
P('Corners: +5V %.2f/%.3f V; 330R, 4.7k, 2.2k each +/-1 %%; external cable + contact %g/%g ohm; T %s C.'%(V5+REXT+(TEMPS,)))
ON={}
for T in TEMPS:
    res=[solve(v5,rf,rs,rser,rext,0.0,T,0.0) for v5,rf,rs,rser,rext in corners(True)]
    ON[T]=(min(r['iled'] for r in res),max(r['iled'] for r in res),min(r['icontact'] for r in res),max(r['icontact'] for r in res))
    P('- %3d C: LED %.3f-%.3f mA, contact (wetting) %.3f-%.3f mA'%(T,*(x*1e3 for x in ON[T])))
P('LED current and wetting current are different quantities: wetting = LED + 4.7k shunt current (+ clamp leakage).\n')
# ------------------------------------------------------------------ 2. OFF state: LED current produced by leakage
P('## 2. Open contact: LED current driven by clamp + TVS leakage (S)')
OFF={}
for T in TEMPS:
    for case,fac in (('typ (G)',1.0),('max-est (A)',CL_MAXFAC)):
        il=CL_LEAK_TYP[T]*fac+TVS_LEAK[T]
        r=max((solve(v5,rf,rs,rser,1e12,0,T,il) for v5,rf,rs,rser,_ in corners(False)),key=lambda q:q['iled'])
        OFF[(T,case)]=(il,r['iled'],r['vc'])
        P('- %3d C %-12s leakage %6.1f uA -> clamp reverse V %.2f V, LED %.3g uA'%(T,case,il*1e6,r['vc'],r['iled']*1e6))
P('')
# ------------------------------------------------------------------ 3. margins per option
def ctr_lo(i,T,age): return CTR_MIN*nctr(i,T)*SPREAD_LO*age
def ctr_hi(i,T): return min(CTR_MAX*nctr(i,T)*SPREAD_HI,CTR_MAX*1.1*SPREAD_HI)
P('## 3. ON and OFF margins per option (C)')
P('ON: Ic(min) = IF(min) x CTR(rank-B min 130 %% x N.CTR(IF) x N.CTR(T) x spread %.1f x ageing) / required = (VDDmax - VIL)/Rpu(min) + IGPIO.'%SPREAD_LO)
P('OFF: allowed = (VDDmin - VIH)/Rpu(max) - IGPIO; used = ICEO + IF(leak) x CTR(rank-B max 260 %% x N.CTR x spread %.1f).'%SPREAD_HI)
P('Margin < 1.0 = fails under that set of assumptions. Typical curves are not guaranteed values: the result is an EVT target, not a proof.\n')
P('| Option | T C | ON margin, no ageing | ON margin, ageing x0.5 | OFF margin, leak typ + ICEO typ | OFF margin, leak typ + ICEO max-est | OFF margin, leak max-est + ICEO typ |')
P('|---|---|---|---|---|---|---|')
TAB={}
for o,(rp,cf) in OPT.items():
    for T in TEMPS:
        ifmin=ON[T][0]
        req=(VDD[1]*(1-VIL_K))/(rp*(1-TOL_R))+IGPIO
        on1=ifmin*ctr_lo(ifmin,T,1.0)/req; on2=ifmin*ctr_lo(ifmin,T,AGE)/req
        allow=(VDD[0]*(1-VIH_K))/(rp*(1+TOL_R))-IGPIO
        def off(case,iceo):
            il,iled,_=OFF[(T,case)]; used=iceo+iled*ctr_hi(iled,T); return allow/used
        m=(on1,on2,off('typ (G)',ICEO_TYP[T]),off('typ (G)',ICEO_MAX[T]),off('max-est (A)',ICEO_TYP[T]))
        TAB[(o,T)]=m
        P('| %s %dk/%dnF | %d | %s |'%(o,rp/1e3,cf*1e9,T,' | '.join(('%.2f'%x if x<100 else '>100')+('' if x>=1 else ' FAIL') for x in m)))
P('')
# ------------------------------------------------------------------ 4. timing
P('## 4. Effective capacitance and edge timing (C)')
P('Ceff = C x (%.2f..%.2f) + 15 pF (GPIO 2 pF + opto + track, A). Pulse input adds R112 1k in series with C35 (included).'%TOL_C)
P('Rise (contact opens): pull-up charges Ceff toward VDD - Ioff x Rpu. Fall (contact closes): opto sinks Ic(min); node settles at VDD - Ic x Rpu.')
P('Requirement (A, from EVT-06a 25 Hz 15/25 ms pulses): edge detected within 7.5 ms (half the 15 ms minimum pulse); DI inputs are debounced in firmware.\n')
P('| Option | tau typ ms | rise ms, 85 C, leak typ + ICEO typ | rise ms, 85 C, ICEO max-est | fall ms, 85 C, ageing x0.5 | fall ms, 85 C, no ageing |')
P('|---|---|---|---|---|---|')
fmt=lambda x:'%.1f'%x if x<1e3 else 'never'
for o,(rp,cf) in OPT.items():
    T=85; cmax=cf*TOL_C[1]+15e-12; tau=rp*cf; vih=VIH_K*VDD[0]; vil=VIL_K*VDD[1]
    rr=[]
    for iceo in (ICEO_TYP[T],ICEO_MAX[T]):
        rmax=rp*(1+TOL_R)+1e3; iled=OFF[(T,'typ (G)')][1]; ioff=iceo+iled*ctr_hi(iled,T)+IGPIO
        vinf=VDD[0]-ioff*rmax; rr.append(rmax*cmax*math.log((vinf-0.2)/(vinf-vih)) if vinf>vih else 1e9)
    ff=[]
    for age in (AGE,1.0):
        ifmin=ON[T][0]; ic=ifmin*ctr_lo(ifmin,T,age); rmax=rp*(1+TOL_R); vinf=VDD[1]-ic*rmax
        ff.append(rmax*cmax*math.log((VDD[1]-vinf)/(vil-vinf)) if vinf<vil else 1e9)
    P('| %s %dk/%dnF | %.2f | %s | %s | %s | %s |'%(o,rp/1e3,cf*1e9,tau*1e3,*map(fmt,[x*1e3 for x in rr+ff])))
P('Fall is modelled with the opto as a current source Ic(min) (conservative: a saturated opto discharges faster).')
P('')
# ------------------------------------------------------------------ 5. faults and feed-resistor dissipation (2.2k and cable now varied)
P('## 5. Fault cases with 2.2k +/-1 % and cable 0/200 ohm (S/C)')
w=[]
for T in (25,85):
    for v5,rf,rs,rser,rext in corners(True):
        r=solve(v5,rf,rs,rser,rext,-28.0,T,0.0); w.append((r['ifeed']**2*rf,r,T,rser,rext))
pw,r,T,rser,rext=max(w,key=lambda q:q[0])
P('- -28 V on the terminal, powered, clamp intact: worst 330R dissipation %.1f mW (feed %.1f mA, LED %.1f mA) at %d C, 2.2k=%.0f, cable %g ohm'%(pw*1e3,r['ifeed']*1e3,r['iled']*1e3,T,rser,rext))
w=[]
for v5,rf,rs,rser,rext in corners(True):
    def f(x,k):
        s,a,c=x; return [((v5-s)/rf-SIG(s-a,85))*1e3,(SIG(s-a,85)-LED(a-c,85)-(a-c)/rs)*1e3,(LED(a-c,85)+(a-c)/rs-(c+28*k)/(rser+rext))*1e3]
    x=np.array([v5*.9,v5*.7,v5*.5])
    for k in np.linspace(0,1,141): x=root(f,x,args=(k,),method='lm').x
    assert max(abs(np.array(f(x,1))))<1e-6
    i=(v5-x[0])/rf; w.append(i*i*rf)
P('- -28 V, powered, clamp failed open: worst 330R dissipation %.1f mW (rating 100 mW at 70 C, about 82 mW at 85 C: A, Yageo linear derating to 155 C)'%(max(w)*1e3))
P('- +28 V: 1N4148W D5x reverse-biased (about 23 V, VRRM 100 V, D); no current in the feed resistor (C).')
P('')
P('## 6. Unpowered board, all five inputs at -28 V (S, rail model A)')
for rl in (1e12,1e6,1e5):
    def f(x):
        v5=x[0]; tot=0.0; xs=x[1:].reshape(5,3)
        out=[]
        for s,a,c in xs:
            i1=(v5-s)/RF; out+=[(i1-SIG(s-a,25))*1e3,(SIG(s-a,25)-LED(a-c,25)-(a-c)/RS)*1e3,(LED(a-c,25)+(a-c)/RS+SCH(-c,25)-(c+28)/RSER)*1e3]; tot+=i1
        out=[(-RAIL(-v5,25)+(0-v5)/rl-tot)*1e3]+out; return out
    x=np.zeros(16)
    for k in np.linspace(0,1,60):
        def g(y,k=k):
            v=f(y); return v
        # continuation on terminal voltage
        def fk(y,k=k):
            v5=y[0]; xs=y[1:].reshape(5,3); tot=0; out=[]
            for s,a,c in xs:
                i1=(v5-s)/RF; out+=[(i1-SIG(s-a,25))*1e3,(SIG(s-a,25)-LED(a-c,25)-(a-c)/RS)*1e3,(LED(a-c,25)+(a-c)/RS+SCH(-c,25)-(c+28*k)/RSER)*1e3]; tot+=i1
            return [(-RAIL(-v5,25)+(0-v5)/rl-tot)*1e3]+out
        x=root(fk,x).x
    P('- rail load %s: +5V = %.3f V (AP63203 VIN and TPS2553 OUT absolute minimum -0.3 V, D)'%('open' if rl>1e11 else '%gk'%(rl/1e3),x[0]))
P('- +28 V: no forward path into +5V/+3V3/RLY_5V through the input stage (C).')
