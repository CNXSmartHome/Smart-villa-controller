#!/usr/bin/env python3
"""SVC-100 DIN R1.2 worst-case numbers. D = datasheet value, A = assumption to be bench-verified.
CALCULATION ONLY: nothing printed here is a test result and nothing here approves mains operation."""
import math
tcu=lambda T:(234.5+T)/(234.5+23)                       # copper, ref 23C
def relay_v(Tamb):
    v=5.0*(1-.025-.0003*max(0,Tamb-25))-.1               # D IRM-10-5: +-2.5% incl. set-up/line/load, 0.03%/C, 200mVpp -> valley
    i4=4*5.2/(125*.9); return v-.030-i4*.085*1.5-.047*.05*1.5, v, i4   # A 30mV copper; D AO3401A 85m, AO3400A 50m (x1.5 hot, A)
print('1) RELAY K1-K4  G5NB-1A4-EL-HA DC5 [D]: coil 125R +-10% at 23C, must-operate <= 75% (3.75V) at 23C; copper +0.39%/K')
print('  coil temp | coil R min..max | must-operate V of a worst-case part')
for T in (23,45,65,85,90,100,110): print('  %4dC | %5.1f..%5.1f R | %.2fV'%(T,112.5*tcu(T),137.5*tcu(T),3.75*tcu(T)))
print('  ambient | min coil V at K.A1-A2 (calc) | coil temp at which margin = 0 | self-heating that can be tolerated')
for a in (25,45,50,60,70):
    v=relay_v(a)[0]; lim=257.5*v/3.75-234.5; print('  %3dC | %.3fV | %.0fC | %+.0fK'%(a,v,lim,lim-a))
print('  The real coil temperature rise in this enclosure is NOT known (R1.1 assumed +40K). No hot-restart guarantee is claimed. EVT-07 measures coil R hot and must-operate V.')
print('2) LOGIC RAIL  AP63203 VIN min 3.8V [D]; D1 B340A Vf max 0.50V at 3A 25C [D]')
v5=relay_v(70)[1]-.03-.5; print('  PSU path at 70C: +5V min %.2fV, margin to 3.8V = %.2fV'%(v5,v5-3.8))
for n,w in (('WiFi',0),('LAN',.132)):
    i33=.50+w+.03; i5=i33*3.3/.85/v5+.07; print('  %s SKU: 3V3 peak %.0fmA -> 5V %.0fmA + 4 coils %.0fmA = %.2fA peak (IRM-10-5: 1.0A at 70C, 0.46A at 80C [D curve])'%(n,i33*1e3,i5*1e3,relay_v(25)[2]*1e3,i5+relay_v(25)[2]))
print('  L1 INTERIM 3.3uH: ripple %.2fA p-p, peak at 0.66A load %.2fA vs Isat 2.2A min [D]; AP63203 peak limit 2.5/2.8/3.1A [D] > Isat -> OPEN'%(1.7*.66/(3.3e-6*1.1e6),.66+1.7*.66/(3.3e-6*1.1e6)/2))
print('3) USB SERVICE MODE  U8 TPS2553 R3 59.0k [D formula]')
R=59.0; mx=22980/R**.94; nm=23950/R**.977; mn=25230/R**1.016; print('  current limit min/nom/max %.0f/%.0f/%.0f mA; kept <= 500 mA (limit NOT raised)'%(mn,nm,mx))
cel=100*.8; cer=22*.6+10*.85; esr=.36      # D C8 EEE-FK1C101P 100uF +-20% Z 0.36R; A: C2 22uF/10V X7R -40% at 5V, C3 10uF/25V X7R -15% at 5V
print('  bulk behind the switch: C8 %.0fuF (ESR %.2fR [D]) + ceramics %.1fuF after DC bias [A] ; 3V3-side caps not counted'%(cel,esr,cer))
print('  VBUS at J5 | load case | input demand | deficit vs MIN limit | hold-up to +5V = 3.8V')
for vb in (4.75,4.40,4.25):
    v0=vb-mn/1e3*.135                         # A: switch 135 mohm hot
    for n,i33 in (('WiFi TX burst, W5500 in reset (service mode)',.53),('WiFi TX burst + W5500 active (NOT allowed on USB)',.662),('ESP32 TX 240mA typ (datasheet typical, not re-read) + 30mA',.27)):
        iin=i33*3.3/.85/3.9+.02; d=iin-mn/1e3
        if d<=0: print('  %.2fV | %s | %.0fmA | none | not limited'%(vb,n,iin*1e3)); continue
        step=d*esr*cel/(cel+cer); dv=v0-3.8-step; t=(cel+cer)*1e-6*dv/d*1e3
        print('  %.2fV | %s | %.0fmA | %.0fmA | %s'%(vb,n,iin*1e3,d*1e3,('%.0f ms (ESR step %.0fmV)'%(t,step*1e3)) if dv>0 else 'NONE: already below 3.8V'))
print('  compare: longest single 802.11b frame ~12 ms [A]. Hold-up is for TX bursts only; USB is NOT a UPS.')
print('  PSU -> USB: at U9 trip (4.38V typ, 4.28..4.48 [D]) +5V = %.2fV; load 0.75A on %.0fuF -> %.2f V/ms -> below 3.8V in %.2f ms, U8 turn-on is ms-class (value not read) -> RESET EXPECTED, by design'%(4.38-.4,470*.8+cel+cer,.75/((470*.8+cel+cer)*1e-6)/1e3,(4.38-.4-3.8)/(.75/((470*.8+cel+cer)*1e-6)/1e3)))
print('  USB -> PSU: U9 releases 120..280 ms [D] after PSU > 4.38V, then Q9 turns U8 off; during overlap D1 blocks PSU<-USB and U8 reverse comparator (135mV, 4ms [D]) blocks USB<-PSU')
print('  VBUS hot-plug: C on VBUS = 1uF + 100nF + snubber 1R/4.7uF = 5.8uF nominal (<= 10uF USB limit); snubber R15 ~ sqrt(L/C) of 1.5uH [A] cable / 1.1uF = %.2f ohm'%math.sqrt(1.5/1.1))
print('  PSU_SENSE (GPIO39 input): PSU_OK high %.2f..%.2fV at pin (VIH 2.475V, abs max 3.6V [D]); USB only: 0V'%(4.70*100/156,5.125*100/156))
print('4) PULSE INPUT (R1.2)  +5V - R111 2.2k/2512 - D55 1N4148W - U15 LED (R113 22k across) - J3.5 - contact - GND')
ifmin=(v5-.72-1.4)/2222-1.4/22000; ifmax=(5.125-.45-1.0)/2178
ctr=1.30*.5*.75*.5; ic=ifmin*ctr; need=3.3/47000+2.3e-6
print('  LED current %.2f..%.2f mA (also the contact wetting current)'%(ifmin*1e3,ifmax*1e3))
print('  CTR rank B 130%% min at 5mA [D] x0.5 (IF~1mA) x0.75 (70C) x0.5 (ageing) [A] = %.0f%% -> Ic %.2f mA vs needed %.3f mA (R110 47k + dark current) = %.1fx'%(ctr*100,ic*1e3,need*1e3,ic/need))
print('  if a non-ranked part (CTR min 50%% [D]) were fitted: %.1fx -> rank B or better is mandatory in the BOM'%(ifmin*.5*.5*.75*.5/need))
print('  dark current 100nA max at 25C [D], x23 at 70C [A] -> high level %.2fV (VIH 2.475V)'%(3.3-2.3e-6*47000))
tau=48e3*100e-9*1.2; tr=tau*math.log(3.3/(3.3-2.475)); tf=100e-9*1.2*(3.3-.825)/(ic-3.3/47000)
print('  filter R110+R112 / C35 (+20%%): contact opens -> GPIO34 reads HIGH after <= %.1f ms; contact closes -> LOW after <= %.1f ms (worst CTR)'%(tr*1e3,tf*1e3))
print('  firmware debounce: LOW valid after 5 ms stable, HIGH valid after 10 ms stable (1 ms sampling)')
print('  MINIMUM VALID PULSE: contact closed >= %.0f ms and open >= %.0f ms -> max %.0f Hz. Meter model not specified -> to confirm'%(15,25,1000/40))
for v in (28,-28):
    if v>0: print('  +28V on J3.5: D55 reverse biased (VR 100V [D]); leakage <= 1uA 25C / ~50uA hot [A] -> LED reverse <= %.1fV via R113 (VR 6V [D]); current into +5V rail = leakage only; no path to +3V3'%(50e-6*22000))
    else:
        i=(5.125+28-.6-1.0)/2178; print('  -28V on J3.5, board powered: loop %.1f mA, R111 %.2f W (2512: 1W per distributor listing, Yageo table not read), LED %.1f mA (max 50 [D])'%(i*1e3,i*i*2178,i*1e3))
        i=(28-.8-.6-1.0)/2178; print('  -28V on J3.5, board unpowered: %.1f mA drawn out of GND through D36/D3 forward; +5V rail sits at about -0.8V [A]; nothing is driven positive -> EVT-06 must confirm no damage'%(i*1e3))
print('  beyond +-28V D35 SMF28CA conducts (VBR 31.1V min [D], 1W at TL=50C [D]): not rated. AC or mains on J3: not protected.')
print('5) DI1-DI4 (unchanged from R1.1): rated dry contact to GND, miswire 0..+28VDC. Negative voltage is NOT rated: -28V gives %.2f W in the 0603 680R'%(((5.125+28-1.6)**2)/680))
imin=(v5-1.4-.8)/680; print('  LED %.1f mA min; CTR margin with rank B and the same derating: %.1fx'%(imin*1e3,imin*1.3*.8*.75*.5/(3.3/22000)))
print('6) GATE HOLD-OFF  GPIO hi-Z, internal pull-up 30k worst [A], R11/21/31/41 4.7k: %.2fV vs AO3400A Vth min 0.65V [D]'%(3.3*4.7/34.7))
print('7) RELAY_ARM  GPIO12 square wave -> R7 1k -> C13 1uF -> D38 BAT54S -> C14 2.2uF // R9 100k -> Q10 gate')
cp=1e-6*.85; ch=2.2e-6
for f in (50,100,1000):
    vo=(3.3*.97-.1-2*.32)/(1+1/(f*cp*100e3*.7))      # D Vf 0.32V at 1mA; A: leakage adds 30% load hot
    print('  heartbeat %4d Hz: ARM_DC = %.2fV (Q10 Vth max 1.45V [D]) margin %.2fV'%(f,vo,vo-1.45))
vo=(3.3*.97-.1-.64)/(1+1/(100*cp*70e3))
print('  heartbeat stops (stuck high, stuck low, reset, flashing): Q10 off after %.0f..%.0f ms (to Vth max / Vth min, C14 -30%%..+20%%)'%(100e3*ch*.7*math.log(vo/1.45)*1e3,100e3*ch*1.2*math.log(3.0/0.65)*1e3))
print('  GPIO12 strap: R8 10k to GND + internal pull-down [D] -> reads 0 at reset = 3.3V flash (correct for WROOM-32UE). C13 blocks DC, so the pump cannot pull GPIO12 high.')
print('8) W5500 crystal: CL = 27/2 + 4pF stray [A] = 17.5pF (18pF required [D]); ABM8G ESR 60R max, drive level 10uW typ / 100uW max [D]; actual drive level not calculated -> EVT-08')
print('9) F1 vs 8/20us surge  source 2 ohm, +325V mains peak, RV1 clamps 775V [D]')
i2t=lambda I:I*I*720*(3.911e-6/2)**7*(0.01243e18)**2
print('  UMT-H 3.15A melting I2t: 39 A2s in the current Schurter table, 43 A2s in older issues and at DigiKey -> 39 is used')
for k,n in ((1000,''),(1500,' (residual with a Type 2 SPD, Up <= 1.5kV)'),(2000,''),(4000,' (OVC III level, no SPD)')):
    I=(k+325-775)/2; print('  %dV%s: %.0fA -> %.1f A2s = %.0f%% of 39 A2s'%(k,n,I,i2t(I),i2t(I)/39*100))
print('  rule of thumb [A]: a fuse survives repeated pulses only below ~20-30% of melting I2t -> without an SPD F1 can open on a 4kV surge')
print('10) UMT-H breaking capacity 1500A at 277VAC [D] -> needs loop impedance >= %.3f ohm. In a consumer unit this cannot be assumed -> upstream gG 10x38 fuse (120kA [D]) required, SD-1'%(230/1500))
