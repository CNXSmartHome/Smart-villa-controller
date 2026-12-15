#!/usr/bin/env python3
"""SVC-100 DIN R1.1 worst-case numbers. D = datasheet value, A = engineering assumption to be bench-verified."""
tcu=lambda T:(234.5+T)/(234.5+23)                       # copper, ref 23C
def relay_v(Tamb,r1=False):
    v=5.0*(1-.025-.0003*max(0,Tamb-25))-.1               # D: tol 2.5% (set-up+line+load), tempco 0.03%/C, 200mVpp ripple -> valley -0.1
    i4=4*5.2/(125*.9); cu=.030                           # D: coil 125R -10%; A: 30 mV copper
    return v-cu-(.5 if r1 else i4*.085*1.5)-.047*.05*1.5, v, i4   # D: AO3401A 85m, AO3400A 50m; A: x1.5 hot. D: SS34 Vf 0.5V max
lim=lambda v:257.5*v/3.75-234.5
print('1) RELAY RAIL  (G5NB DC5: must-operate max 75% = 3.75V at coil 23C [D], 125R +-10% [D])')
print('  Tamb | PSU valley | coil V R1.1 (R1) | cold coil needs, margin R1.1 (R1) | just-released hot coil +40K [A] needs, margin R1.1')
for a in (25,40,45,50,60,70):
    v,psu,i4=relay_v(a); o=relay_v(a,True)[0]; c=3.75*tcu(a); h=3.75*tcu(a+40)
    print('  %3dC | %.3fV | %.3fV (%.3fV) | %.2fV %+.2f (%+.2f) | %.2fV %+.2f'%(a,psu,v,o,c,v-c,o-c,h,v-h))
hot=next(a for a in range(0,100) if relay_v(a)[0]<3.75*tcu(a+40)); cold=next(a for a in range(0,120) if relay_v(a)[0]<3.75*tcu(a)); cold1=next(a for a in range(0,120) if relay_v(a,True)[0]<3.75*tcu(a))
print('  first pull-in guaranteed below %dC (R1: %dC); immediate OFF->ON after long ON guaranteed below %dC'%(cold,cold1,hot))
print('2) LOGIC RAIL / BUCK (AP63203: VIN min 3.8V, UVLO rising 3.70V max [D])')
v5=relay_v(70)[1]-.03-.5; print('  PSU path at 70C: +5V min %.2fV, margin to 3.8V = %.2fV'%(v5,v5-3.8))
for n,w in (('WiFi',0),('LAN',.132)):
    i33=.50+w+.03; i5=i33*3.3/.85/v5+.07; tot=i5+relay_v(25)[2]
    print('  %s SKU: 3V3 peak %.0fmA -> 5V logic %.0fmA + 4 coils %.0fmA = %.2fA peak'%(n,i33*1e3,i5*1e3,relay_v(25)[2]*1e3,tot))
print('  IRM-10-5 2A derating [D curve]: 50C 2.0A | 60C 1.5A | 70C 1.0A | 80C 0.46A | 85C 0.2A  -> LAN peak fits to 70C, not at 80C')
R=59.0; mx=22980/R**.94; nm=23950/R**.977; mn=25230/R**1.016
print('3) USB: TPS2553 RILIM 59.0k -> limit min/nom/max %.0f/%.0f/%.0f mA (target max <=500)'%(mn,nm,mx))
C=(22+10+100+22)*1e-6; print('  R1: 470uF+32uF directly on VBUS through a diode (USB 2.0 limit 10uF). R1.1: 1.1uF on VBUS; %.0fuF behind switch charges in %.1f ms at %.0f mA'%(C*1e6,C*5/(nm/1e3)*1e3,nm))
vb=4.25; print('  VBUS 4.25V [A, worst cable] -> +5V %.2fV, margin %.2fV'%(vb-.5*.135,vb-.5*.135-3.8))
for n,i in (('WiFi SKU peak',.53),('LAN SKU peak',.662)): print('  %s needs %.0fmA from USB at 4.5V (min limit %.0f) -> bulk C must carry the peak, bench-verify'%(n,i*3.3/.85/4.5*1e3+20,mn))
print('4) PULSE GPIO34: 3V3 via 22k, 3.3k series, BAT54S, 1k'); lo=3.3*3.3/25.3; print('  closed contact %.2fV (VIL max 0.825V)'%lo)
for v in (24,28,-24,-28):
    n=3.3+.4 if v>0 else -.4; i=(v-n)/3300; print('  terminal %+dV: %.1fmA, R111 %.0fmW (1206 250mW), node %.2fV, GPIO injection <%.2fmA'%(v,i*1e3,i*i*3300*1e3,n,max(0,abs(n)-(3.6 if v>0 else .3))/1000*1e3))
print('  NOTE +28V pushes %.1fmA into +3V3 through D37: less than the board load, so the rail is not lifted while running; with the board unpowered it back-feeds +3V3'%((28-3.7)/3.3))
print('5) DI: +5V-680R-1N4148W-LED-contact')
imin=(v5-1.4-.8)/680; imax=(5.17-.3-1.1-.6)/680; need=3.3/22000
print('  LED %.1f..%.1f mA; collector available %.2fmA (CTR 50%% x0.8 low-If x0.8 hot x0.5 aged [A]) vs %.2fmA needed = %.1fx'%(imin*1e3,imax*1e3,imin*.5*.8*.8*.5*1e3,need*1e3,imin*.5*.8*.8*.5/need))
print('6) Gate hold-off: GPIO hi-Z, worst internal pull-up 30k [A]: %.2fV vs AO3400A Vth min 0.65V [D]'%(3.3*4.7/34.7))
print('7) W5500 crystal: CL = 27/2 + 4pF stray [A] = %.1fpF (required 18pF [D]); R1 was %.1fpF'%(17.5,13))
print('8) F1 vs 8/20us surge (generator 2 ohm L-N, +325V mains peak, MOV holds 775V [D, clamps higher at kA => conservative])')
i2t=lambda I:I*I*720*(3.911e-6/2)**7*(0.01243e18)**2
for k in (1000,2000,4000):
    I=(k+325-775)/2; print('  %dV: %.0fA -> %.1f A2s | T2A melts 11.8 [D], T3.15A melts 43 [D] -> T3.15A uses %.0f%%'%(k,I,i2t(I),i2t(I)/43*100))
print('  PSU inrush 40A pk [D] ~0.5ms half-sine [A] = %.2f A2s'%(.5*1600*.0005))
print('9) UMT-H breaks 1500A at 277VAC [D]: needs loop impedance >= %.3f ohm; 1.5mm2 Cu 12.1 mohm/m -> %.1f m of cable run (L+N) from a stiff 230V source'%(230/1500,230/1500/.0121/2))
