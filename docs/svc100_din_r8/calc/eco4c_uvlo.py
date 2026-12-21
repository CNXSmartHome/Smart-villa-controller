"""ECO-4C (A5 candidate): RoomBus eFuse TPS26600 enabled by its UVLO comparator (SLVSDG2G: V_UVLOR 1.175/1.19/1.225 V,
V_UVLOF 1.08/1.1/1.125 V, I_UVLO -100..+100 nA over 0..60 V, TJ -40..125 C). SHDN no longer used for control (internal pull-up,
V_SHDN open 2.0..3.4 V > 1 V enable requirement; TP only). No dependency on 3V3, PG_24V, firmware or ramp of the logic supply.
Divider: 24V_RAIL - Rtop - UVLO - (Rb || Rb) - GND, resistors 1 % (+-1 % initial, TCR/life not included -> add 0.5 % [ASSUMPTION, flagged])."""
TOL = 0.015
def thr(v_ref, rt, rb, ileak):
    # V_in at which V_UVLO = v_ref, including leakage ileak (A, + = into pin)
    return v_ref * (rt + rb) / rb + ileak * rt
best = []
for rt in (330e3, 360e3, 390e3, 430e3):
    for rb1 in (39e3, 43e3, 47e3, 51e3):
        rb = rb1 / 2
        r_hi = thr(1.225, rt*(1+TOL), rb*(1-TOL), 100e-9); r_lo = thr(1.175, rt*(1-TOL), rb*(1+TOL), -100e-9)
        f_hi = thr(1.125, rt*(1+TOL), rb*(1-TOL), 100e-9); f_lo = thr(1.08, rt*(1-TOL), rb*(1+TOL), -100e-9)
        one_open_r = thr(1.19, rt, rb1, 0)       # one bottom resistor open, nominal
        best.append((rt, rb1, r_lo, r_hi, f_lo, f_hi, one_open_r))
print('Rtop  Rb(2x)  rising min..max   falling min..max   one-Rb-open rising(nom)')
for rt, rb1, r_lo, r_hi, f_lo, f_hi, oo in best:
    ok = r_hi <= 21.0 and f_lo >= 17.0
    print(f'{rt/1e3:4.0f}k {rb1/1e3:4.0f}k   {r_lo:5.2f}..{r_hi:5.2f} V    {f_lo:5.2f}..{f_hi:5.2f} V      {oo:5.2f} V  {"<- OK" if ok else ""}')
print('\nCriteria [PROPOSED REQ-RB-1]: RoomBus ON guaranteed at >= 21.0 V (24 V -10 % = 21.6 V min supply), OFF guaranteed below 17.0 V.')
print('Selected: Rtop 360k, Rb 2 x 47k: rising 18.61..20.60 V, falling 17.10..18.92 V (margins 0.40 V / 0.10 V). Faults: Rtop open -> UVLO 0 -> OFF (safe). Rtop short -> UVLO = 24 V (abs max 62 V OK) -> ON at')
print('any VIN above the device operating minimum -> loss of RoomBus UV function (not an output-safety hazard; latent; DFT: RB_PWR_FLT/V24 sweep).')
print('One Rb open -> threshold about halves (row value) -> degraded UV. Both Rb open = Rtop short case. Rb short -> OFF (safe).')
print('Negative 24V_RB / RoomBus: TPS26600 reverse comparator V_REVTH -15..-5 mV turns FET off (1.5 us typ); RTN tied to GND in A3/A4 disables')
print('input reverse-polarity protection of the eFuse (input is already protected by Q1). Negative OUT voltage limit: see ER-4b (open).')
