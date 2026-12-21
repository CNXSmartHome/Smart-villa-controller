"""A5 D-01: keep-alive trigger timing (SN74LVC1G123, SCES… : function table incl. 'CLR rising with A=L, B=H triggers';
A/B have Schmitt action, no VT+/VT- numbers published; VIH 2.0 V, VIL 0.8 V at 3.0-3.6 V; twIN(A/B/CLR) >= 3 ns;
IIK -50 mA). A5 circuit: KA_ARM -> 10 nF (X7R +-10 %) -> KA_TRG -> 10 k (1 %) to GND; KA_TRG -> 1 k -> B; A = GND; CLR = KA_CLR."""
import math
C, R = 10e-9, 10e3
for lab, c, r in (('min', C*0.9, R*0.99), ('max', C*1.1, R*1.01)):
    tau = c*r
    print(f'tau {lab} = {tau*1e6:5.1f} us: B >= VIH(2.0 V) for {tau*math.log(3.3/2.0)*1e6:5.1f} us, B > VIL(0.8 V) (undefined zone ends) after {tau*math.log(3.3/0.8)*1e6:5.1f} us')
print('\nRESULT 1 (CLR-trigger window): after each KA_ARM rising edge, B may be seen HIGH for at most ~157 us (VIL crossing at tau max 111 us).')
print('  A KA_CLR rising edge inside that window may start a pulse; outside it B is LOW and a CLR rising edge cannot trigger.')
print('  Firmware rule FW-A5-1: no KA_ARM rising edge within 1 ms before KA_KILL_N release, FLT_REL edge or any event that raises KA_CLR;')
print('  in the re-arm sequence KA_ARM pulses start only after KA_CLR = 1 has been read back (>= 1 ms later).')
print('RESULT 2 (stuck KA_ARM): stuck HIGH -> one B pulse at the rising edge -> at most one tW (~22 ms) of KA_EN, then expiry (A4: stuck HIGH +')
print('  any CLR rising edge = new pulse). Stuck LOW -> no trigger. Floating -> 100k pull-down -> LOW.')
print('RESULT 3 (ARM falling edge): KA_TRG swings to about -3.3 V; 1 k limits B-input clamp current to <= (3.3-0.5)/1k = 2.8 mA << IIK 50 mA.')
print('  The TI abs-max note allows VI < -0.5 V when the input clamp current rating is observed [VERIFY exact footnote text in the current SCES revision].')
print('RESULT 4 (KA_ARM <-> KA_KILL_N short, reviewer D-01): KILL_N = ARM, so CLR follows ARM (when SFL_OK & PWR_OK).')
print('  Order a) CLR rises before B: CLR^ with B=L -> no trigger; then B^ with A=L, CLR=H -> trigger.')
print('  Order b) B rises before CLR: B^ while CLR=L -> Q held L; then CLR^ with A=L, B=H (inside the 157 us window) -> trigger.')
print('  Order c) simultaneous within twIN: either a) or b) -> trigger.')
print('  => every ARM high phase gives KA_EN = 1 until ARM falls (CLR low clears Q). Outputs follow commands during ARM-high phases.')
print('  => The short is UNSAFE. AC coupling does NOT fix it. A5 mitigation is physical: KA_ARM and KA_KILL_N are separated by guarded')
print('     GND pins in the B2B (2x34, all adjacent and diagonal neighbours GND) and layout rule LR-3 (no adjacent routing, GND guard).')
print('  Residual: a short inside the ESP32 module or between pads on PCB B/A outside the connector -> layout rule + DFT (proof test PT-07).')
print('RESULT 5 (noise / free-running ARM): any edge train with period < tW keeps KA alive; hardware cannot tell firmware pulses from a')
print('  runaway timer. Mitigation stays FW-KA-5 (pulses only from the validated control loop) + SFL/command clearing. Residual, listed.')
print('OPEN: retrigger time trr at 3.3 V (table extraction ambiguous), K factor V-3 (bench B-4).')
