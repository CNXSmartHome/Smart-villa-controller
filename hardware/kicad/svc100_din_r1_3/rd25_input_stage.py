#!/usr/bin/env python3
"""SVC-100 DIN EVT - RD-25 additions to input_stage_r13c.py (schematic baseline unchanged).
Reuses every model and parameter of input_stage_r13c.py (classes D/G/A/C as listed there) and adds:
 1. combined pessimistic OFF case: ICEO max-est AND clamp leakage max-est at the same time
 2. edge-timing sweep over all temperature corners (-10/25/70/85 C), worst assumptions per edge
 3. CTR below 0.1 mA: sensitivity of the OFF result to the extrapolation (Fig.5 starts at 0.1 mA)
 4. unpowered -28 V rail model over temperature, resistor tolerance and rail-diode model spread
 5. optional DNP contingency: a low-VF Schottky footprint from GND to +5V (not fitted in the baseline)
Everything here is a model result (C on A/G inputs); nothing is a PASS. Run: python3 rd25_input_stage.py > rd25_input_stage.txt"""
import io, contextlib, math, itertools, numpy as np, os
from scipy.optimize import root
G={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'input_stage_r13c.py')).read(),G)
globals().update({k:v for k,v in G.items() if not k.startswith('__')})
P=print
P('# SVC-100 DIN EVT - RD-25 input-stage additions\n')
P('Baseline: schematic R1.3c unchanged; option A 47k/100nF baseline, B 68k/68nF and C 100k/47nF EVT assembly alternatives (RD-21).')
P('All inputs come from input_stage_r13c.py. G = typical graph values, A = assumptions. Results are model outputs (C), not limits; EVT-06/06c/06g measurements decide.\n')
# ---------------------------------------------------------------- 1 combined pessimistic OFF
P('## 1. Combined pessimistic OFF case (ICEO max-est + clamp leakage max-est together)')
P('| Option | T C | leakage uA | LED uA | ICEO nA | OFF margin |'); P('|---|---|---|---|---|---|')
COMB={}
for o,(rp,cf) in OPT.items():
    for T in TEMPS:
        il,iled,_=OFF[(T,'max-est (A)')]
        allow=(VDD[0]*(1-VIH_K))/(rp*(1+TOL_R))-IGPIO
        used=ICEO_MAX[T]+iled*ctr_hi(iled,T); m=allow/used; COMB[(o,T)]=m
        P('| %s | %d | %.1f | %.3g | %.3g | %.2f%s |'%(o,T,il*1e6,iled*1e6,ICEO_MAX[T]*1e9,m,'' if m>=1 else ' FAIL'))
P('')
# ---------------------------------------------------------------- 2 timing sweep
P('## 2. Edge timing, all temperature corners (worst assumptions per edge)')
P('Rise = contact opens (pull-up charges Ceff max against ICEO max-est + leakage-driven LED current, max-est leakage). Fall = contact closes (Ic min, ageing x0.5).')
P('Criterion (A, EVT-06a): edge detected within 7.5 ms. "never" = the node never crosses the threshold under that assumption set.\n')
P('| Option | T C | rise ms (leak max + ICEO max) | rise ms (typ) | fall ms (ageing x0.5) | fall ms (no ageing) |'); P('|---|---|---|---|---|---|')
fmt=lambda x:'never' if x>=1e3 else '%.2f'%x
TIM={}
for o,(rp,cf) in OPT.items():
    cmax=cf*TOL_C[1]+15e-12; vih=VIH_K*VDD[0]; vil=VIL_K*VDD[1]
    for T in TEMPS:
        rr=[]
        for case,iceo in (('max-est (A)',ICEO_MAX[T]),('typ (G)',ICEO_TYP[T])):
            rmax=rp*(1+TOL_R)+1e3; iled=OFF[(T,case)][1]; ioff=iceo+iled*ctr_hi(iled,T)+IGPIO
            vinf=VDD[0]-ioff*rmax; rr.append(rmax*cmax*math.log((vinf-0.2)/(vinf-vih))*1e3 if vinf>vih else 1e9)
        ff=[]
        for age in (AGE,1.0):
            ifmin=ON[T][0]; ic=ifmin*ctr_lo(ifmin,T,age); rmax=rp*(1+TOL_R); vinf=VDD[1]-ic*rmax
            ff.append(rmax*cmax*math.log((VDD[1]-vinf)/(vil-vinf))*1e3 if vinf<vil else 1e9)
        TIM[(o,T)]=rr+ff
        bad=' FAIL' if max(rr[0],ff[0])>7.5 else ''
        P('| %s | %d | %s | %s | %s | %s |%s'%(o,T,*map(fmt,rr+ff),bad))
P('')
# ---------------------------------------------------------------- 3 CTR extrapolation
P('## 3. CTR below 0.1 mA (Fig.5 has no data below IF = 0.1 mA)')
P('input_stage_r13c.nctr() holds N.CTR at its 0.1 mA value (0.03) for smaller currents (np.interp end clamp).')
P('For OFF this is used as the upper bound: real phototransistor CTR normally keeps falling at lower IF, so a flat extension over-estimates Ic(off) (conservative).')
P('The test below replaces the flat value with stronger values to show how much the conclusion depends on it. ON is not affected: IF(min) in the ON state is %.2f mA (> 0.1 mA, inside the graph).\n'%(min(ON[T][0] for T in TEMPS)*1e3))
P('Where the leakage-driven LED current is already >= 0.1 mA (85 C, max-est leakage) the graph applies and the substitution has no effect.')
P('| Option | T C | N.CTR used below 0.1 mA | OFF margin (pessimistic leak + ICEO) |'); P('|---|---|---|---|')
for o,(rp,cf) in OPT.items():
    for T in (70,85):
        il,iled,_=OFF[(T,'max-est (A)')]; allow=(VDD[0]*(1-VIH_K))/(rp*(1+TOL_R))-IGPIO
        for n in (0.03,0.15,1.0):
            ctr=ctr_hi(iled,T) if iled>=1e-4 else min(CTR_MAX*n*np.interp(T,*NCTR_T)*SPREAD_HI,CTR_MAX*1.1*SPREAD_HI)
            m=allow/(ICEO_MAX[T]+iled*ctr)
            P('| %s | %d | %.2f%s | %.2f%s |'%(o,T,n,' (model)' if n==0.03 else ' (bound: no fall-off)' if n==1 else '',m,'' if m>=1 else ' FAIL'))
P('')
# ---------------------------------------------------------------- 4 unpowered rail
P('## 4. Unpowered board, all five inputs at -28 V: rail model across temperature and tolerance')
P('Criterion (A, EVT test plan UPR): +5V >= -0.25 V. Absolute minimum on +5V parts: AP63203 VIN and TPS2553 OUT -0.3 V (D).')
P('Rail model (A): D36 SMAJ5.0A forward + buck body diodes, fitted 0.60 V at 1 mA / 0.75 V at 100 mA, tc -2 mV/K. Spread: VF x0.85 (low) .. x1.0 (nominal).\n')
from scipy.optimize import brentq
XW=None
def unpowered(T,kf,ks,kr,railk,rl=1e12,extra=None):
    """Nested solve (C): for a trial +5V value solve one input branch (3 nodes, mA scale, well conditioned), then find the +5V value
    where 5 x branch current + rail diode + rail load (+ optional DNP Schottky) = 0 with brentq. Returns (+5V, rail-diode current)."""
    rail=dmodel(0.60*railk,1e-3,0.75*railk,100e-3,-2.0e-3)
    cache={}
    def branch(v5):
        def f(y):
            s,a,c=y; i1=(v5-s)/(RF*kf)
            return [(i1-SIG(s-a,T))*1e3,(SIG(s-a,T)-LED(a-c,T)-(a-c)/(RS*ks))*1e3,(LED(a-c,T)+(a-c)/(RS*ks)+SCH(-c,T)-(c+28)/(RSER*kr))*1e3]
        y=cache.get('y',np.array([v5,v5,-0.3]))
        r=root(f,y,method='lm',options={'xtol':1e-15,'ftol':1e-15,'maxiter':50000}); y=r.x
        assert max(abs(np.array(f(y))))<1e-9,(T,v5,max(abs(np.array(f(y)))))
        cache['y']=y; return (v5-y[0])/(RF*kf)            # current leaving the rail into the input branch
    def bal(v5):
        ix=extra(-v5,T) if extra else 0.0
        return 5*branch(v5)-rail(-v5,T)-ix-(0-v5)/rl       # rail outflow minus inflow
    v=brentq(bal,-0.6,-1e-6,xtol=1e-7)
    return v, rail(-v,T)
P('| T C | rail VF | worst +5V V | rail-diode current uA | vs -0.25 V | vs -0.3 V abs max |'); P('|---|---|---|---|---|---|')
UPR={}
for T in TEMPS:
    for railk,lab in ((1.0,'nominal'),(0.85,'low x0.85')):
        XW=None
        w=min((unpowered(T,kf,ks,kr,railk) for kf,ks,kr in itertools.product((0.99,1.01),repeat=3)),key=lambda q:q[0])
        UPR[(T,lab)]=w
        P('| %d | %s | %.3f | %.3g | %s | %s |'%(T,lab,w[0],w[1]*1e6,'OK' if w[0]>=-0.25 else 'FAIL','OK' if w[0]>=-0.3 else 'FAIL'))
P('')
P('Observation (C): the rail-diode current at these points is in the nA-uA range. Almost all of the -28 V fault current flows through the input Schottky clamps to GND;')
P('the +5V rail only receives what passes the 1N4148W/LED/330R branch. With an OPEN rail (no load) the result is set by the diode low-current extrapolation, which is an assumption.')
P('Real unpowered rail load (A): AP63203 VIN, TPS2553, LED and divider paths. Sweep of a resistive rail load (25 C and -10 C, nominal rail model, worst resistor tolerance):\n')
P('| T C | rail load | worst +5V V | vs -0.25 V |'); P('|---|---|---|---|')
for T in (-10,25):
    for rl in (1e12,10e6,1e6,100e3):
        XW=None
        w=min((unpowered(T,kf,ks,kr,1.0,rl=rl) for kf,ks,kr in itertools.product((0.99,1.01),repeat=3)),key=lambda q:q[0])
        P('| %d | %s | %.3f | %s |'%(T,'open' if rl>1e11 else '%g k'%(rl/1e3),w[0],'OK' if w[0]>=-0.25 else 'FAIL'))
P('A measured unpowered rail resistance (EVT-01c) and a measured UPR test decide; the open-rail number is a bound, not a prediction.')
P('')
# ---------------------------------------------------------------- 5 contingency
P('## 5. Contingency (DNP in baseline): low-VF Schottky footprint from GND (anode) to +5V (cathode)')
P('Candidate class (A): 40 V / 3 A SMA Schottky, about 0.30 V at 100 mA, 0.22 V at 10 mA (generic curve; part not selected). Fitted only if EVT-UPR fails.\n')
SK=dmodel(0.22,10e-3,0.30,100e-3,-1.5e-3)
P('| T C | rail VF | +5V with DNP fitted V | vs -0.25 V |'); P('|---|---|---|---|')
for T in TEMPS:
    for railk,lab in ((1.0,'nominal'),(0.85,'low x0.85')):
        XW=None
        w=min((unpowered(T,kf,ks,kr,railk,extra=SK) for kf,ks,kr in itertools.product((0.99,1.01),repeat=3)),key=lambda q:q[0])
        P('| %d | %s | %.3f | %s |'%(T,lab,w[0],'OK' if w[0]>=-0.25 else 'FAIL'))
P('\nNote: the Schottky reverse leakage at +5 V (hot) loads the 5 V rail by up to about 1 mA (A) - acceptable against the buck output, to be confirmed with the chosen part.')
