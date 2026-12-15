#!/usr/bin/env python3
"""R1.3b input-stage verification (RD-09). Classes: S = simulation (models in clamp_candidates_sim.py),
G = read from a datasheet graph (typical, not guaranteed), A = assumption, C = calculation."""
import io,contextlib,itertools,numpy as np
with contextlib.redirect_stdout(io.StringIO()): import clamp_candidates_sim as m
cl=m.C['PMEG6010CEJ'][0]; P=print
P('# R1.3b input-stage verification (RD-09)\n')
# ---- 1. tolerance corners: LED current and contact wetting current
P('## 1. LED current and contact (wetting) current, contact closed, all tolerance corners (S)')
P('Corners: +5V 4.18 / 5.125 V; feed 330R +/-1 %; shunt 4.7k +/-1 %; series 2.2k +/-1 % (+100 ohm cable in model).')
rows=[]
for v,rf,rs in itertools.product((4.18,5.125),(330*.99,330*1.01),(4700*.99,4700*1.01)):
    m.RF,m.RS=rf,rs
    led,_,_=m.powered(cl,v,0)
    # contact current = current in series R = LED + shunt; recompute from node: solve again for V(A-C)
    vled=1.4*m.VT*np.log(led/1e-15+1); ic=led+vled/rs
    rows.append((v,rf,rs,led,ic))
lmin=min(r[3] for r in rows); lmax=max(r[3] for r in rows); cmin=min(r[4] for r in rows); cmax=max(r[4] for r in rows)
P('- LED current %.2f .. %.2f mA; contact (wetting) current %.2f .. %.2f mA'%(lmin*1e3,lmax*1e3,cmin*1e3,cmax*1e3))
P('- Wetting current is the current through the field contact and the 2.2k; LED current is the part of it that passes the LED (the rest goes through the 4.7k shunt). EVT-06 must measure both.')
P('- About 1 mA is a low wetting current for silver/tin contacts; gold-plated, reed and transistor (open-collector) outputs are suitable. Field device requirement to be stated in the installation guide (A).')
# ---- 2. CTR margin
P('\n## 2. Optocoupler CTR at the actual operating current (LTV-817S rank B)')
ctr_min=1.30
nctr_if=lambda i: 10**np.interp(np.log10(i*1e3),np.log10([0.1,0.5,1,5]),np.log10([0.03,0.15,0.27,1.0]))  # G: Fig.5 Rev.U, read by eye
for T,nt in ((25,1.0),(70,0.78),(85,0.65)):  # G: Fig.7
  for age in (1.0,0.5):  # A: 0.5 = end-of-life assumption, no Lite-On number used
    ic=lmin*ctr_min*nctr_if(lmin)*nt*age
    for rp in (47e3,100e3):
        need=(3.3-0.825)/rp+1e-6   # VIL = 0.25 VDD, + 1 uA GPIO/ICEO allowance
        P('- %d C, ageing x%.1f, pull-up %dk: Ic(min) %.0f uA, needed %.0f uA -> margin %.2fx'%(T,age,rp/1e3,ic*1e6,need*1e6,ic/need))
P('- N.CTR at %.2f mA read from Fig.5 = %.2f (R1.3 design_calc assumed 0.5: optimistic). Fig.7: 0.78 at 70 C, 0.65 at 85 C (G).'%(lmin*1e3,nctr_if(lmin)))
# ---- 3. hot leakage
P('\n## 3. Clamp hot leakage vs false-trigger threshold (contact open)')
o,vc=m.false_trigger(4700)
P('- Reverse voltage on clamp about %.1f V; threshold %.0f uA (GPIO below VIH, CTR max 260 %% at 5 mA, conservative: real N.CTR at uA LED current is far below 1)'%(vc,o['VIH']*1e6))
for T,il in ((85,(60e-6,70e-6)),(125,(600e-6,700e-6))):
    P('- %d C typical leakage %.0f-%.0f uA (G, PMEG6010CEJ Fig.2, Jan 2023, independently re-read: consistent with reviewer) -> %s'%(T,il[0]*1e6,il[1]*1e6,'margin %.1fx on typical'%(o['VIH']/il[1]) if il[1]<o['VIH'] else '**exceeds threshold: inputs not valid at 125 C**'))
P('- No guaranteed hot maximum is published; EVT-06c target < 90 uA at 85 C kept.')
# ---- 4. 330R fault dissipation
P('\n## 4. Feed resistor (330R 0603, 100 mW at 70 C, Yageo RC0603) fault dissipation (S/C)')
m.RF,m.RS=330*.99,4700*.99
led,icl,_=m.powered(cl,5.125,-28); P('- -28 V on terminal, powered, clamp intact: feed current %.1f mA -> %.0f mW'%(led*1e3+0,(led+0.0)**2*330*1e3))
clopen=(1e-30,1.0)
ledo,_,_=m.powered(clopen,5.125,-28); ish=1.0/4700
P('- -28 V, powered, clamp open (failed): feed current about %.1f mA -> %.0f mW'%((ledo+ish)*1e3,(ledo+ish)**2*330*1e3))
P('- +28 V on terminal, powered: D5x blocks (1N4148W reverse about 23 V, VRRM 100 V); feed current about 0 -> about 0 mW')
P('- Terminal shorted to GND (normal closed contact): %.2f mA -> %.2f mW'%(cmax*1e3,cmax**2*330*1e3))
P('- Worst case %.0f mW = %.0f %% of the 70 C rating; 0603 rating at higher board temperature must be derated (Yageo: linear to 0 at 155 C) -> at 85 C about 82 mW available (C).'%((ledo+ish)**2*330*1e3,(ledo+ish)**2*330*1e3/100*100))
# ---- 5. unpowered rail, +28 and -28
P('\n## 5. Unpowered board, miswire on all five inputs (S)')
m.RF,m.RS=330,4700
for vt in (-28.0,):
    for rl in (1e12,1e6,1e5):
        P('- %+d V, rail load %s: +5V rail %.3f V'%(vt,'open' if rl>1e11 else '%gk'%(rl/1e3),m.unpowered(cl,vt,5,rl)[0]))
P('- +28 V: no forward path into +5V (D5x reverse-biased); rail stays at 0 V except leakage (1N4148W IR, nA). Partial powering cannot occur through the input stage (C).')
P('- Proposed EVT-06d acceptance: unpowered +5V, +3V3, RLY_5V each within -0.25 .. +0.10 V; EN stays low; no LED, UART or RF activity.')
