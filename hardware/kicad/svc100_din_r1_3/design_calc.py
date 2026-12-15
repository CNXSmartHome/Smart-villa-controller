#!/usr/bin/env python3
"""SVC-100 DIN R1.3 worst-case numbers. CALCULATION ONLY. Tags: [D] datasheet value read, [A] assumption, [C] calculated here.
Nothing printed here is a test result and nothing here approves mains operation."""
import math
tcu=lambda T:(234.5+T)/(234.5+23)
I4=4*5.2/(125*.9)                                       # [C] 4 coils at 5.2V, 125R -10% [D]
def psu(T): return 5.0*(1-.025-.0003*max(0,T-25))-.1    # [D] IRM-10-5 +-2.5%, 0.03%/C, 200mVpp
def coil(T): return psu(T)-.030-I4*.060*1.5-.047*.05*1.5   # Q8 AO3401A 60 mohm max at VGS -4.5V [D] x1.5 hot [A]; Q1-4 48 mohm at 2.5V [D]
print('1) RELAY RAIL (Q8 AO3401A RDS(on) max 60 mohm at VGS=-4.5V [D, AOS product page; older datasheet 55])')
print('  ambient | +5V_PSU valley | Q8 VGS | coil V min | coil temp limit | tolerable self-heating')
for a in (25,45,50,60,70):
    v=coil(a); lim=257.5*v/3.75-234.5; print('  %3dC | %.3fV | %.2fV | %.3fV | %.0fC | %+.0fK'%(a,psu(a),-psu(a),v,lim,lim-a))
print('  |VGS(Q8)| >= %.2fV > 4.5V where 60 mohm is specified [D] -> the RDS(on) used is a datasheet point, not an extrapolation'%psu(70))
print('2) RELAY_ARM (U16 SN74LVC1G123DCTR)')
i6=5.125/10e3; print('  R6 10k: Q7+Q10 sink %.2f mA max [C]'%(i6*1e3))
print('  Q10 VGS = U16 VOH >= VCC-0.1V at IOH -100uA [D] -> >= 3.10V at +3V3 3.2V min (R9 100k load 33uA); RDS(on) <= 48 mohm at VGS 2.5V [D] -> Vds %.0f uV'%(i6*.048*1e6))
print('  Q7  VGS = EN (3.2V min) - %.0f uV -> RDS(on) <= 48 mohm [D]; RLY_INH low level %.0f uV -> Q8 fully enhanced'%(i6*.048*1e6,2*i6*.048*1e6))
print('  OFF: Q7 or Q10 off -> R6 pulls Q8 gate to source; Q7/Q10 IDSS assumed <= 1uA [A, not read] -> |VGS(Q8)| <= 10 mV vs |VGS(th)| min 0.5V [D]')
tmin=.9*100e3*.99*1e-6*.9*.85*.9; tmax=1.3*100e3*1.01*1e-6*1.1*1.15
print('  tw = K*Rext*Cext: K 0.9..1.3 read from TI Fig. 5-6 [D, plot]; check point 10k/10nF = 100..110 us at 3.3V [D]')
print('  Rext 100k 1%%, Cext 1uF X5R: -10%% tol, -15%% temp, -10%% DC bias [A] -> tw %.0f .. %.0f ms [C]'%(tmin*1e3,tmax*1e3))
print('  heartbeat requirement: rising edge every <= 20 ms -> %.1fx margin to tw min; a stall longer than tw disarms'%(tmin/.020))
tq=10e3*645e-12*math.log(5.125/.5); tg=7e-9/i6
print('  Q8 turn-off after Q10 opens: RC to |Vth|min 0.5V = %.0f us; gate charge 7nC/%.2fmA = %.0f us [D Ciss 645pF, Qg 7nC] -> <= %.0f us'%(tq*1e6,i6*1e3,tg*1e6,max(tq,tg)*1e6*1.5))
print('  heartbeat stop -> RLY_5V off: <= %.0f ms + 0.03 ms; relay release with 1N4148W clamp: NOT KNOWN (G5NB release time not read) -> EVT-04b'%(tmax*1e3))
print('  GPIO12 strap: R8 10k to GND, U16 B leakage +-1uA [D] -> %.0f mV at sampling; tH 1 ms after EN [D] satisfied (B is an input, GPIO12 undriven until app)'%(1e-6*10e3*1e3))
print('3) INPUTS DI1-DI4 and PULSE (R1.3 stage: +5V - 680R - 1N4148W - LED (22k shunt) - node C - 2.2k/2512 - terminal; BAT54WS GND->C)')
v5=psu(70)-.03-.5
for n,vr in (('min',v5),('max',5.125)):
    R=(680*(1.01 if n=='min' else .99))+(2200*(1.01 if n=='min' else .99)); vf=(.72+1.4) if n=='min' else (.5+1.0)
    i=(vr-vf)/R; print('  LED / wetting current %s: %.2f mA'%(n,i*1e3))
imin=(v5-2.12)/(691+2222); ic=imin*1.3*.5*.75*.5
print('  CTR rank B 130%% [D] x0.5 low IF x0.75 at 70C x0.5 ageing [A] -> Ic %.3f mA vs 3.3V/47k + 2.3uA = %.3f mA -> %.1fx'%(ic*1e3,(3.3/47e3+2.3e-6)*1e3,ic/(3.3/47e3+2.3e-6)))
for v in (28,-28):
    if v<0:
        i=(28-.32)/2178; print('  -28V on terminal: clamp D6x/D65 conducts, %.1f mA from GND, R(2.2k) %.0f mW in a 2512 (rating not read from Yageo table) ; +5V rail NOT in the path'%(i*1e3,i*i*2178*1e3))
    else: print('  +28V on terminal: clamp reverse (IR 2uA at 25V [D]); D5x/D55 reverse; no current into any rail')
print('  all five inputs at -28V at once: %.2f W total in the series resistors [C]'%(5*((28-.32)/2178)**2*2178))
print('  beyond +-28V the SMF28CA conducts (VBR 31.1V min [D]); AC on J3 is not supported')
print('  DI response: R(47k)*C(100nF) = 4.7 ms; pulse as before (47k/100nF): min pulse 15 ms closed / 25 ms open, 25 Hz max')
print('4) USB PROGRAMMING / DIAGNOSTIC MODE (USB only, before firmware, LAN SKU, worst case)')
L=[('ESP32 CPU active, Wi-Fi off, 240 MHz dual core (modem-sleep 30..68 mA [D])',68),('W5500 held in reset by R123 pull-down (current in reset not read) [A]',15),('CH340C (not read) [A]',20),('THVD1406 idle, U16, supervisors [A]',2),('HMI PWR LED 1k from 3V3 [C]',1.3)]
i33=sum(x for _,x in L)
for n,x in L: print('  3V3: %-72s %5.1f mA'%(n,x))
vb=4.75; v5u=vb-.40*.135; i5=i33*3.3/.85/v5u+5*1.14
print('  -> +5V side at VBUS %.2fV: %.0f mA (buck 85%% [A]) + 5 input LEDs closed %.1f mA = %.0f mA; field 5V (J3.8) is fed from +5V_PSU = 0 mA'%(vb,i33*3.3/.85/v5u,5*1.14,i5))
print('  USB 2.0 unit load before configuration 100 mA: calculated %.0f mA -> margin %.0f mA, depends on two unread values -> EVT-02'%(i5,100-i5))
print('  Relays cannot energise: no +5V_PSU (D1 blocks +5V -> +5V_PSU) [N]')
print('  Wi-Fi ON in USB mode needs firmware opt-in; peak 3V3 0.53 A -> 548 mA > 401 mA min limit: brown-out possible, not supported')
print('5) L1 Coilcraft XAL4030-472MEC [D]: 4.7uH +-20%, DCR max 44.1 mohm, Isat 4.6A (30% drop, 25C), Irms 3.9A (20C rise)')
d=3.3/5.125; ri=3.3*(1-d)/(3.76e-6*1.0e6)
print('  ripple at L-20%%, f 1.0 MHz [A]: %.2f A p-p; peak at 0.70 A load: %.2f A'%(ri,.7+ri/2))
print('  overload: AP63203 HS peak limit 2.5/2.8/3.1A, LS valley limit 2.5/3.2/3.9A [D] -> inductor current <= ~3.9A + small ripple: %.0f%% of Isat(25C); Isat at hot not read'%(3.9/4.6*100))
print('  copper loss at 0.7A: %.0f mW; AP63203 table value 3.9uH, 2.2-10uH allowed [D] -> 4.7uH needs load-step test EVT-01b'%(.7**2*.0441*1e3))
