"""A4 thermal and power budget per variant (worst case continuous). [ESTIMATE] where marked; datasheet values cited.
Coil current per output: design limit 0.5 A (R8 spec), typical CHINT NCH8 24 V AC/DC coil hold 0.1 A [ESTIMATE until CHINT reply].
RoomBus eFuse current limit 1.2 A (R_ILIM 10k). Field AUX PTC 0.2 A hold each. IR head PTC 0.1 A (SVC-200)."""
H = 7.0                                   # W/m2K natural convection, DIN housing in enclosure [ASSUMPTION, same as A3/4M study]
def rise(P, W=107.6): return P / (H * 2 * (W * 89.7 + W * 60.0) / 1e6)
def budget(nch, i_coil, label):
    I_out = nch * i_coil
    I_rb, I_aux = 1.2, 0.2 * (2 if nch == 6 else 1)
    I_ir = 0.1 if nch == 6 else 0.0
    i3v3 = 0.180 + 0.010 * 2 + (0.06 if nch == 6 else 0.0) + 0.02 * (3 if nch == 6 else 2)   # ESP32 avg 180 mA (WiFi bursts higher), IOX, transceivers driving
    p3 = 3.3 * i3v3; eta = 0.82                                   # LMR51610 at ~0.25 A 24->3.3 V [ESTIMATE from SLUSEY1B efficiency curve region]
    I_buck_in = p3 / eta / 24.0
    I_in = I_out + I_rb + I_aux + I_ir + I_buck_in
    P = {}
    P['input fuse F1 27 mOhm (JFC1206-1450FS)'] = I_in**2 * 0.027
    P['reverse FET DMPH6050 2 halves || 55 mOhm@125C each'] = I_in**2 * 0.055 / 2
    nA = min(nch, 4); nB = nch - nA
    P['rail switch A back-to-back 2x55 mOhm'] = (nA * i_coil)**2 * 0.110
    P['rail switch B back-to-back 2x55 mOhm'] = (nB * i_coil)**2 * 0.110
    P['TPS4H160 channels (165 mOhm max@25C, x1.6 hot)'] = nch * i_coil**2 * 0.165 * 1.6
    P['TPS4H160 quiescent (VS 24 V x ~5 mA per device)'] = 24 * 0.005 * (2 if nch == 6 else 1)
    P['TPS26600 RoomBus 150 mOhm x 1.2 A'] = 1.2**2 * 0.150
    P['buck loss'] = p3 / eta - p3
    P['3V3 loads (ESP32, logic, transceivers)'] = p3
    P['readback/sense dividers, LEDs, misc'] = 0.05 + 0.02 * nch
    tot = sum(P.values())
    print(f'### {label}: I_in {I_in:.2f} A (outputs {I_out:.2f}, RB {I_rb}, AUX {I_aux:.1f}, IR {I_ir}, buck {I_buck_in*1000:.0f} mA)')
    for k, v in P.items(): print(f'  {k:55s} {v:6.3f} W')
    print(f'  TOTAL {tot:.2f} W -> housing rise ~ +{rise(tot):.0f} K (6M, h={H})   | F1 4.5 A: {"OK" if I_in <= 3.0 else "OVER usable (~3.0 A at 55 C derating) - PWR-1"}')
    return I_in, tot
for nch, lab in ((4, 'SVC-100 4CH'), (6, 'SVC-200 6CH')):
    for ic in (0.1, 0.5):
        budget(nch, ic, f'{lab} @ {ic} A/coil'); print()
print('Hot spots: rail switch A at 4x0.5 A = 0.44 W in SO-8 (RthJA ~ 60-90 K/W board dependent) -> +26..40 K local; TPS4H160 EP must be soldered to a copper area.')
print('Datasheet RthJA values on the final copper are layout-dependent: thermal closure needs layout + bench (B-series).')
