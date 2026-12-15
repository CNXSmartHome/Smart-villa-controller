#!/usr/bin/env python3
"""EVT-R5 RD-49: PSU_SENSE (GPIO39) and U17 ON margins/timing, R5 10k included.
PSU_OK = TLV803M open drain, R5 10k pull-up to +5V_PSU; R12 56k PSU_OK->PSU_SENSE; R13 100k PSU_SENSE->GND; C15 100nF.
Inputs (D): ESP32 VIH = 0.75*VDD, VIL = 0.25*VDD; TPS22918 ON VIH 1.0 V min, VIL 0.5 V max, abs 5.5 V;
IRM-10-5 output tolerance +/-2.5 %; TLV803M VIT 4.38 V, accuracy ~2.3 %, delay 200 ms; resistors 1 % (Yageo RC0603FR).
Leakage of GPIO39 (50 nA) and ON pin neglected (<0.01 %)."""
import math
R5,R12,R13,C=10e3,56e3,100e3,100e-9; tol=0.01
def vs(V,lo):   # divider output, lo=True -> worst low
    a,b,c=(R5*(1+tol),R12*(1+tol),R13*(1-tol)) if lo else (R5*(1-tol),R12*(1-tol),R13*(1+tol))
    return V*c/(a+b+c)
out=[]
p=lambda s:(out.append(s),print(s))
p('Nominal  +5V_PSU 5.000 V -> PSU_SENSE %.3f V   (reviewer value 3.012 V)'%(5*R13/(R5+R12+R13)))
for V,lab in ((4.875,'PSU low  (5 V -2.5 %)'),(5.125,'PSU high (5 V +2.5 %)'),(4.38*1.023,'brown-out edge, just above max VIT (4.48 V)')):
    p('%-45s lo %.3f V  hi %.3f V'%(lab,vs(V,True),vs(V,False)))
for vdd in (3.0,3.3,3.6):
    vih=0.75*vdd; lo=vs(4.875,True)
    p('GPIO39 VIH at VDD %.1f V = %.3f V -> margin at PSU low %+.3f V (%s)'%(vdd,vih,lo-vih,'PASS' if lo>vih else 'FAIL'))
lo_be=vs(4.38*1.023,True); p('Brown-out edge vs VIH(3.6 V)=2.70 V: %.3f V -> %s (undefined logic zone during brown-out only)'%(lo_be,'PASS' if lo_be>2.7 else 'NOT GUARANTEED'))
p('U17 ON: min %.3f V vs VIH 1.0 V (margin %+.2f V); max %.3f V vs abs max 5.5 V'%(vs(4.875,True),vs(4.875,True)-1,vs(5.125,False)))
Vth=5*R13/(R5+R12+R13); Rth=1/(1/(R5+R12)+1/R13); tr=Rth*C; Rf=1/(1/R12+1/R13); tf=Rf*C
t_up=lambda v:-tr*math.log(1-v/Vth)*1e3; t_dn=lambda v:tf*math.log(Vth/v)*1e3
p('Rise (after TLV803 200 ms delay): tau %.2f ms; U17 ON>1.0 V at %.2f ms; GPIO39 > 2.475 V (VDD 3.3) at %.2f ms'%(tr*1e3,t_up(1.0),t_up(2.475)))
p('Fall (PSU_OK pulled low): tau %.2f ms; GPIO39 < 0.825 V at %.2f ms; U17 ON < 1.0 V at %.2f ms, < 0.5 V at %.2f ms'%(tf*1e3,t_dn(0.825),t_dn(1.0),t_dn(0.5)))
# +5V_PSU decay from VIT (4.38) to the level where +3V3 buck (AP63203) drops out (~3.6 V, A) on C1 470 uF only
for I in (0.2,0.5):
    p('+5V_PSU 4.38 -> 3.6 V on 470 uF at %.1f A: %.2f ms (A: other caps/PSU output stage ignored) -> +3V3 can collapse before U17 ON falls'%(I,470e-6*0.78/I*1e3))
open('PSU-SENSE-CALC-R5.txt','w').write('\n'.join(out)+'\n')
