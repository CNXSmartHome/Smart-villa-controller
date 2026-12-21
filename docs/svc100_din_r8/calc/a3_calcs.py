"""A3 worst-case calculations. Every input carries its source in a comment; [ASSUMPTION] marks values not from a datasheet."""
import numpy as np
V33 = (3.175, 3.373)                                   # A2 §8.1: LMR51610 FB 68k/22k, VREF 0.8 V +-1.5 %, 1 % R
print('=== ER-1 IN_ANY (diode-OR of 4 x 74LVC08 outputs, 10k pull-down, TCA9555 P06 input)')
# TCA9555 SCPS200E §7.3: VIH = 0.7 VCC, VIL = 0.3 VCC; §7.5: IIL max -100 uA at VI = GND (internal pull-up, value not specified)
# 74LVC08A (Nexperia/TI): VOH >= VCC - 0.2 V at IOH = -100 uA (VCC 1.65-3.6 V) [VERIFY Nexperia 74LVC08A DS table 7]
# 1N4148WS: VF <= 0.715 V at 1 mA (25 C) [VERIFY vendor sheet]; at -40 C add +0.14 V (-2 mV/K x 65 K) [ESTIMATE]
# BAT54WS (proposal): VF <= 0.32 V at 1 mA, 0.40 V at 10 mA (25 C) [VERIFY]; -40 C +0.10 V [ESTIMATE]
for vcc in V33:
    rpu = vcc / 100e-6                                  # worst (strongest) internal pull-up from IIL max
    low = vcc * 10e3 / (10e3 + rpu)
    print(f'  VCC {vcc}: LOW = {low:.3f} V vs VIL {0.3*vcc:.3f} V -> margin {0.3*vcc-low:+.3f} V')
    for dn, vf25, dvf in (('1N4148WS', 0.715, 0.14), ('BAT54WS', 0.32, 0.10)):
        for tname, vf in (('25C', vf25), ('-40C', vf25 + dvf)):
            high = vcc - 0.2 - vf                        # pull-up only helps; ignored
            print(f'      {dn} {tname}: HIGH = {high:.3f} V vs VIH {0.7*vcc:.3f} V -> margin {high-0.7*vcc:+.3f} V')
print('=== ER-3 OUT_FAULT_N (wired-AND: 4.7k series per board, 47k pull-up on Core)')
# TPS4H160 SLVSCV8E §6.5: VOL(FAULT) <= 0.2 V at 2 mA; abs max FAULT -0.3..7 V, current -30..10 mA (§6.1)
# Receivers: 74LVC1G10/1G32 VIL 0.8 V, VIH 2.0 V (SCES794G-class LVC, VCC 3-3.6 V); ESP32-S3 VIL 0.25 VDD, VIH 0.75 VDD
for vcc in V33:
    i = vcc / (47e3 + 4.7e3); low = 0.2 + i * 4.7e3
    vil = min(0.8, 0.25 * vcc)
    print(f'  VCC {vcc}: single-board fault LOW = {low:.3f} V vs VIL {vil:.3f} -> margin {vil-low:+.3f} V')
    for leak_uA in (12, 30):                            # 2 LVC inputs 5 uA + Ioff 10 uA ... ; 30 uA if FAULT leakage of 2 drivers ~ 8 uA each [UNSPECIFIED]
        high = vcc - leak_uA * 1e-6 * 47e3; vih = max(2.0, 0.75 * vcc)
        print(f'      HIGH with {leak_uA} uA total leakage = {high:.3f} V vs VIH {vih:.3f} -> margin {high-vih:+.3f} V')
print('  Loss of GND on Expansion driver: FAULT pin may rise toward VS (not specified by TI). Current into OUT_FAULT_N')
print(f'  through 4.7k: <= {(24-3.9)/4.7e3*1e3:.1f} mA, clamped by ESP32 GPIO diode to ~3.9 V (no LVC input clamp: LVC inputs are 5.5 V tolerant).')
print('=== Buck LMR51610XDBVR: 400 kHz (340-460 kHz), SLUSEY1B §6.5; L 22 uH -20 %')
for vin in (19.0, 24.0, 30.3):
    D = 3.3 / vin; dI = (vin - 3.3) * D / (22e-6 * 0.8 * 340e3)
    print(f'  VIN {vin}: dI {dI*1e3:.0f} mA, Ipk @0.555 A = {0.555 + dI/2:.2f} A (HS limit min 1.25 A, Isat 2 A); dV(Cout 2x~15uF eff) = {dI/(8*340e3*30e-6)*1e3:.1f} mV + ESR')
print('  Dropout (SLUSEY1B Eq.5, toff_min 200 ns typ): VIN_min ~ 3.3/(1-400k*200n) = %.2f V; UVLO falling 3.4 V min -> use 4.0 V as end of hold-up' % (3.3 / (1 - 400e3 * 200e-9)))
print('=== Hold-up model (220 uF -20 %, from UV trip to buck VIN 4.0 V)')
C = 220e-6 * 0.8
def hold(v0, i_aux, p_33, backfeed_A, v_end=4.0):
    v, t, dt = v0, 0.0, 1e-6
    while v > v_end and t < 1.0:
        i = p_33 / (0.85 * v) + i_aux + backfeed_A + 0.002   # buck input + AUX + backfeed + dividers
        v -= i * dt / C; t += dt
    return t
for v0 in (18.37, 20.06):
    for aux in (0.0, 0.2, 0.4):
        for bf in (0.0, 0.1, 1.0):
            for p in (3.3 * 0.555, 3.3 * 0.15):
                t = hold(v0, aux, p, bf)
                if (aux, bf) in ((0, 0), (0.2, 0), (0.4, 0), (0, 0.1), (0, 1.0), (0.4, 1.0)):
                    print(f'  trip {v0:5.2f} V  AUX {aux:.1f} A  backfeed {bf:.1f} A  3V3 load {p/3.3*1e3:4.0f} mA -> {t*1e3:6.2f} ms')
print('  Backfeed path: Q1 (DMPH6050SSD rev-pol P-MOS) is ON while VGS < -Vth, so it conducts in BOTH directions:')
print('  after the PSU turns off, the board bulk feeds every other load on the 24 V line (other boards, PSU bleeder).')
print('  -> hold-up is NOT guaranteed by hardware unless Q1 becomes an ideal diode (proposal ECO-8, LM74700-Q1 C2941042).')
print('=== Fuse I2t (pre-arcing / melting)')
# JFC1206FS (JDT, rev 23/08/18): 1450FS 27 mOhm I2t 2.62 A2s; 1350FS 40 mOhm 1.68 A2s; 1800FS 10 mOhm 6.8 A2s (at 10 In)
# 0466.500 (Littelfuse): 0.248 Ohm, melting I2t 0.006 A2s, 63 V, 50 A @ 63 VDC; 200 % <= 5 s, 300 % <= 0.2 s
for Rtot in (0.2, 0.4):
    i2t = 220e-6 * 24**2 / (2 * Rtot)
    print(f'  hot-plug inrush into 220 uF, R_total {Rtot} Ohm: I2t {i2t:.3f} A2s -> F1 4.5 A margin x{2.62/i2t:.1f}, Exp 3.5 A x{1.68/i2t:.1f} (JDT: fuse I2t >= 4 x pulse)')
i2t_buck = (10e-6 * 24 / 88e-6)**2 * 88e-6 / 2
print(f'  F2 at power-up (10 uF buck input charged with the rail, tau ~88 us): I2t {i2t_buck:.1e} A2s vs 0.006 -> x{0.006/i2t_buck:.0f}')
for Rtot in (0.40, 0.60):
    e = 220e-6 * (24 - 7.3)**2 / (2 * Rtot)
    print(f'  CB-1 bulk discharge into SMBJ3V3 through F2+L1 (R {Rtot} Ohm): I2t {e:.3f} A2s = x{e/0.006:.0f} melting I2t -> F2 opens without PSU current')
for ipsu in (1.5, 2.6, 5.0):
    print(f'  PSU-only (bulk degraded) at {ipsu} A: adiabatic melt time ~ {0.006/ipsu**2*1e3:.2f} ms; 466 spec 300 % (1.5 A) opens <= 0.2 s')
print('=== V-2 DMPH6050SSDQ-13 (DS38774 Rev.1-2, Fig.12 SOA, Tc 25 C single pulse, read from the plot +-30 %)')
soa = {'100us': 280, '1ms': 47, '10ms': 10, '100ms': 4.1, '1s': 2.2, '10s': 1.3}   # W, constant-power segments read from Fig. 12
print('  read constant-power levels (W):', soa)
print('  Fig.7: RDS(on) @ -10 V rises ~0.035 Ohm (25 C) -> ~0.055 (125 C) -> ~0.072 (175 C)  i.e. x1.6 at 125 C')
E = 0.5 * 10.1e-6 * 24**2
print(f'  Q2 start-up, rail switch charging 24V_OUT_SW (10.1 uF): E = {E*1e3:.1f} mJ independent of ramp time')
for t_ramp in (3e-6, 133e-6, 1e-3):
    I = 10.1e-6 * 24 / t_ramp; P = 12 * I
    print(f'    ramp {t_ramp*1e6:7.0f} us -> I {I:6.2f} A, mid-ramp P ~ {P:7.1f} W at VDS 12 V')
print('    existing gate drive (10k/10k, Qgd ~5.5 nC from Fig.11, plateau current ~1.8 mA) -> plateau ~3 us: OUTSIDE the plotted SOA (<100 us not given)')
print('    proposal ECO-7: 10 nF Miller C RAIL_G -> 24V_OUT_SW gives ~133 us ramp: 1.8 A, 22 W at 12 V; 100 us envelope at 12 V ~ 23 A -> inside')
for n_short in (1, 4):
    I = n_short * 2.0 + 1.26
    print(f'  Q1/Q2 during {n_short}-channel short at TPS4H160 limit (max 2.0 A each) + RoomBus 1.26 A: I {I:.2f} A, VDS {I*0.072*2:.2f} V (Q2 series, 175 C): RDS-limited region, 10 ms line at 1 V ~ 10 A -> inside')
print('=== V-7 48 V passive-PoE miswire on a field bus (A-B differential 48 V, worst case)')
for R, name in ((120, 'TERM120'), (100.1, 'TERM120||604')):
    print(f'  {name}: {48**2/R:.1f} W in the termination (0805 rated 0.125 W) -> destroyed in < 1 s without protection')
print(f'  bias 560 Ohm to GND with 48 V on A: {48**2/560:.1f} W; bias 560 Ohm to 3V3 with 48 V on A: {(48-3.3)/560*1e3:.0f} mA back-fed into 3V3')
print('  SMAJ30CA (VBR 33.3 V min) conducts at 48 V -> sustained TVS current limited only by the source; SMAJ58CA (VWM 58 V) does not conduct at 52.8 V')
