"""RD-A8-01 driver-input RC filter worst-case timing (A8). Not a guarantee of field behaviour; bench B-16 required.
Sources: TPS4H160-Q1 SLVSCV8E VIH 2 V min; VIL 0.8 V and R(logic,pd) 100-230k taken from the TPS2H160-Q1 sister table [VERIFY in TPS4H160 table].
74LVC08A output into a light load: VOH ~= VCC (3.3 V rail, TPS7B86 +-0.85 %)."""
import math
VIH, VIL = 2.0, 0.8
VCC = (3.3*(1-0.0085), 3.3*(1+0.0085))
Rs = (4.7e3*0.99, 4.7e3*1.01); Rext = (100e3*0.99, 100e3*1.01); Rint = (100e3, 230e3)
def par(a, b): return a*b/(a+b)
def case(C, Rser, Rpd, V):
    Vth = V*Rpd/(Rser+Rpd); tau = C*par(Rser, Rpd); return Vth, tau
def run(Rfo, CN):
    out = []
    for label, C in (('68nF nominal', 68e-9), ('68nF -10% tol -20% DC-bias (fast corner)', 68e-9*0.9*0.8), ('68nF +10% (slow corner)', 68e-9*1.1)):
        pass
    # rejection: fastest charge = min C, min Rser, max Rpd, max V
    Cmin = CN*0.9*0.8; Cmax = CN*1.1
    Vth, tau = case(Cmin, Rs[0], par(Rext[1], Rint[1]), VCC[1])
    t_rej = tau*math.log(Vth/(Vth-VIL))
    out.append(f'Glitch rejection (input held HIGH, cap starts at 0 V): Vth={Vth:.3f} V tau={tau*1e6:.0f} us -> reaches VIL 0.8 V after >= {t_rej*1e6:.0f} us (fast corner)')
    out.append(f'  margin vs 30 us reviewer window: {t_rej/30e-6:.1f}x')
    # on delay worst = max C, max Rser, min Rpd, min V
    Vth2, tau2 = case(Cmax, Rs[1], par(Rext[0], Rint[0]), VCC[0])
    t_on = tau2*math.log(Vth2/(Vth2-VIH))
    out.append(f'ON delay to VIH 2.0 V (slow corner): Vth={Vth2:.3f} V tau={tau2*1e6:.0f} us -> {t_on*1e6:.0f} us')
    # fast off: diode Vf 0.3 V (BAT54WS at ~10 mA ~0.4 V typ, use 0.4 worst), AND output VOL ~0.2 V
    Vf = 0.4; Vol = 0.2; Rd = par(Rfo, Rs[0])
    t_off = Cmax*Rd*math.log((VCC[1]-Vf-Vol)/(VIL-Vf-Vol))
    ipk = (VCC[1]-Vf-Vol)/Rfo
    out.append(f'Fast-OFF with {Rfo:.0f} R: discharge to below VIL in <= {t_off*1e6:.1f} us (C max, Vf 0.4 V, VOL 0.2 V); peak sink per channel {ipk*1e3:.1f} mA, 4 ch simultaneous {4*ipk*1e3:.0f} mA')
    return out
for CN, R in ((68e-9, 100), (68e-9, 220), (100e-9, 220)):
    print(f'--- C {CN*1e9:.0f} nF X7R, fast-OFF {R} R'); print('\n'.join(run(R, CN)))
print('74LVC08A abs max continuous output current +-50 mA/pin, VCC/GND current +-100 mA [VERIFY TI SCAS283]: 100 R gives ~4x27 mA = 108 mA with all four channels turning off together -> exceeds GND rating; A8 selection: 100 nF X7R 25 V + 220 R (>= 3x margin at fast corner incl. -20 % DC bias).')
