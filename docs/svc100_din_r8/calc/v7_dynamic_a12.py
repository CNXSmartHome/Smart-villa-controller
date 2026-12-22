"""RD-A12-02 V-7 dynamic protection model rev 2 (replaces v7_dynamic_a11.py, whose TISP firing voltage was hard-coded to
78 V - reviewer finding A11). Time step 2 ns. One leg: source (V(t), Rs) -> TBU -> node N -> TISP4070H3BJ (+ parasitic L) to
GND, AC termination 120R+100nF to the other leg (0 V), THVD2410 input ~96 kOhm. Arithmetic model of datasheet limits,
NOT SPICE and NOT a measurement; every [VERIFY] value must be replaced by the maker's curve or a test.

Datasheet values used (Bourns TISP4xxxH3BJ, rev. Jan 2007; Bourns TBU-CA):
  TISP4070H3BJ: VDRM 58 V; V(BO) max 70 V at dv/dt 750 V/ms (Rsource 300 Ohm); impulse V(BO) max 78 V at dv/dt <= 1000 V/us,
  di/dt 20 A/us; I(BO) 0.15-0.6 A; IH 0.15-0.6 A (25 C); VT max 3 V at 5 A; ITSP 300 A 8/20, 100 A 10/1000.
  TBU-CA065-200-WH: Itrigger 200 min / 300 typ / 400 max mA; Rdevice 8.6-9.8 Ohm; Vreset typ 16 V; tblock ~1 us; Vimp 650 V.
Model choices (each swept or flagged):
  * TISP breakdown region: V = VBR + (VBO_eff - VBR) * I / I(BO); VBR = VDRM x 1.03 [VERIFY]; switches to on-state when
    I > I(BO); on-state V = 1.0 V + 0.4 Ohm x I (fits VT <= 3 V at 5 A) [VERIFY]; turns off when I < IH.
  * VBO_eff(dv/dt): log-linear between the two datasheet points (750 V/ms -> 70 V, 1000 V/us -> 78 V); above 1000 V/us the same
    slope is EXTRAPOLATED and the result is flagged - no datasheet value exists there.
  * Temperature: VDRM, VBR, V(BO) x (1 + 0.001 x (T - 25)) [VERIFY Bourns 'normalised breakover voltage vs Tj'];
    IH x (1 - 0.006 x (T - 25)) [VERIFY 'normalised holding current vs Tj'].
  * TBU: trips when |I| > Itrig; during tblock (1 us) the current is limited to <= the value at trip, ramping to 0.5 mA;
    stays blocked while |V across TBU| > Vreset (16 V; 12-20 V swept), then resets after 1 us [VERIFY reset time].
  * Parasitic L in the TISP branch and its GND return: 10 / 25 nH.
"""
import math
DT = 2e-9
def tisp_vbo(dvdt, T):   # dvdt in V/s
    k = 1 + 0.001 * (T - 25)
    x0, y0, x1, y1 = math.log10(750e3), 70.0, math.log10(1000e6), 78.0
    x = math.log10(max(dvdt, 1.0))
    v = y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x > x0 else y0
    return v * k, x > x1
def run(src, T_end, Rs, DT=2e-9, T=25, ibo=0.6, ih=0.15, itrig=0.4, vreset=16.0, L=25e-9, rtbu=9.8, tisp=True, cm=False, cnode=200e-12, vbrk=1.03):
    k = 1 + 0.001 * (T - 25); vdrm = 58 * k; vbr = vdrm * vbrk; ih_t = ih * (1 - 0.006 * (T - 25))
    st = 'on'; tb = 0.0; ilim = 0.0; ton = False; vc = 0.0; il = 0.0
    vn = 0.0; vmax = 0.0; vbo_used = 0.0; extrap = False; ipk = 0.0; trips = 0; resets = 0; e_tisp = 0.0; e_tbu = 0.0
    t = 0.0; vprev = 0.0; dvdt_max = 0.0; p_end = 0.0; overs = 0.0; ivals = []
    while t < T_end:
        vs = src(t)
        # TBU element current law
        if st == 'on': rser = Rs + rtbu
        # node: TISP branch modelled as voltage source + L; solve with previous il (explicit for L)
        g = 1 / 120.0 + 1 / 96e3
        if st == 'on':
            i_tbu = (vs - vn) / rser
        else:
            lim = ilim if st == 'blocking' else 0.5e-3
            i_tbu = max(-lim, min(lim, (vs - vn) / (Rs + rtbu)))
        # TISP branch: v = V0 + Rk * il (on-state or breakdown), coupled to the node cap - implicit (backward Euler) LC step
        i_rc = 0.0 if cm else (vn - vc) * (1 / 120.0); i_in = vn / 96e3
        A = vn + DT / cnode * (i_tbu - i_rc - i_in)
        branch = None
        if tisp:
            sgn = 1.0 if (A if abs(A) > abs(vn) else vn) >= 0 else -1.0
            if ton: branch = (sgn * 1.0, 0.4)
            elif abs(A) >= vbr or abs(il) > 0:
                vbo, ex = tisp_vbo(dvdt_max, T); vbo_used = max(vbo_used, vbo); extrap |= ex
                branch = (sgn * vbr, (vbo - vbr) / ibo)
        if branch is None:
            il = 0.0; vn_new = A
        else:
            V0, Rk = branch
            il_new = (il + DT / L * (A - V0)) / (1 + DT / L * Rk + DT * DT / (L * cnode))
            if not ton and il_new * sgn <= 0: il_new = 0.0   # breakdown region conducts only away from zero
            il = il_new; vn_new = A - DT / cnode * il
        vn = vn_new
        if tisp and not ton and abs(il) > ibo: ton = True
        if ton and abs(il) < ih_t: ton = False
        vc += i_rc / 100e-9 * DT
        dv = abs(vn - vprev) / DT; vprev = vn
        if abs(vn) < 80: dvdt_max = max(dvdt_max, dv) if abs(vn) > 0.5 * vdrm else dvdt_max
        vmax = max(vmax, abs(vn)); ipk = max(ipk, abs(i_tbu))
        e_tisp += abs(vn * il) * DT; e_tbu += (i_tbu ** 2 * rtbu) * DT if st == 'on' else abs((vs - vn) * i_tbu) * DT
        if st == 'on' and abs(i_tbu) > itrig: st, tb, ilim = 'blocking', t, abs(i_tbu); trips += 1
        elif st == 'blocking':
            ilim = max(0.5e-3, ilim * (1 - DT / max(1e-9, 1e-6 - (t - tb))))
            if t - tb >= 1e-6: st, tb = 'blocked', t
        elif st == 'blocked' and abs(vs - vn) < vreset and t - tb > 1e-6: st = 'on'; resets += 1
        t += DT
        ivals.append(abs(i_tbu)) if t > T_end * 0.9 else None
    p_end = abs(vn * il) if il else 0.0
    p_end = max(p_end, abs(vn * i_tbu) if not ton and abs(vn) >= vbr else 0.0)
    return dict(vmax=vmax, vbo=vbo_used, extrap=extrap, ipk=ipk, trips=trips, resets=resets, e_tisp=e_tisp, ton=ton, st=st,
                p_tisp=p_end, iavg=sum(ivals) / max(1, len(ivals)), dvdt=dvdt_max)
def surge(Vp, tr=1.2e-6, tf=50e-6):   # double exponential approximation of 1.2/50
    a, b = 1 / (tf * 1.44), 2.5 / tr
    return lambda t: Vp * 1.04 * (math.exp(-a * t) - math.exp(-b * t))
out = []; p = out.append
p('# V-7 dynamic model rev 2 (A12) - generated by calc/v7_dynamic_a12.py\n')
p('## 1. Surge, TBU-CA065-200 + TISP4070H3BJ, no GDT (worst case), node capacitance 200 pF (TISP 140 pF + THVD + layout) [VERIFY]\n')
p('DM = surge on one leg, other leg held at 0 V through the 120 Ohm + 100 nF AC termination; CM = both legs rise together, so the termination '
  'carries no current and only the TISP limits the node. 2 Ohm source.\n')
p('| mode | surge | T (C) | I(BO) | Itrig | L | node peak | V(BO) used | dv/dt at node | > 70 V | > 78 V | extrapolated | TBU peak I | TISP energy | end |')
p('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
worst = 0
for cm in (False, True):
  for Vp in (500.0, 1000.0):
    for T in (-20, 25, 70):
      for ibo in (0.15, 0.6):
        for itr in (0.2, 0.4):
          for L in (10e-9, 25e-9):
                    r = run(surge(Vp), 60e-6, 2.0, T=T, ibo=ibo, itrig=itr, L=L, cm=cm)
                    worst = max(worst, r['vmax'])
                    p(f"| {'CM' if cm else 'DM'} | {Vp:.0f} V | {T} | {ibo} A | {itr*1e3:.0f} mA | {L*1e9:.0f} nH | {r['vmax']:.1f} V | {r['vbo']:.1f} V | {r['dvdt']/1e6:.0f} V/us | {'yes' if r['vmax']>70 else 'no'} | {'**yes**' if r['vmax']>78 else 'no'} | {'**yes**' if r['extrap'] else 'no'} | {r['ipk']:.1f} A | {r['e_tisp']*1e3:.2f} mJ | TBU {r['st']}, TISP {'on' if r['ton'] else 'off'} |")
p(f'\nWorst node peak {worst:.1f} V.\n')
p('Findings: (1) **DM**: the TBU limits the line current to <= Itrigger and the 120 Ohm AC termination to the other leg then holds the node '
  'below ~46 V - the TISP does not reach breakover. (2) **CM** (both legs together, termination carries nothing): only ~200 pF loads the node, '
  'dv/dt reaches tens of kV/us - **far outside the 1000 V/us impulse-breakover test condition**, so V(BO) is extrapolated (flagged) and the node '
  'reaches 77-87 V. The TISP stays in its breakdown region (TBU current <= 0.4 A < I(BO) max 0.6 A) and may not switch on at all. The THVD2410 '
  '+-70 V bus-pin abs max is exceeded in every CM row. This is a part-choice property: a 58 V standoff protector cannot clamp below 70 V.\n')
p('### 1b. CM sensitivity: added node capacitance to GND per leg (candidate, signal-integrity impact not yet checked)\n')
p('| Cnode | surge | T | node peak | dv/dt | extrapolated |'); p('|---|---|---|---|---|---|')
for cn in (200e-12, 1.2e-9, 2.4e-9):
    for Vp in (500.0, 1000.0):
        for T in (-20, 70):
            r = run(surge(Vp), 60e-6, 2.0, T=T, ibo=0.6, itrig=0.4, L=25e-9, cm=True, cnode=cn)
            p(f"| {cn*1e12:.0f} pF | {Vp:.0f} V | {T} | {r['vmax']:.1f} V | {r['dvdt']/1e6:.0f} V/us | {'**yes**' if r['extrap'] else 'no'} |")
p('\nWith 1.2-2.4 nF the dv/dt returns inside the datasheet test range (no extrapolation), but the node still reaches 64-78 V: capacitance does not '
  'bring the peak under the THVD2410 rating. Closing V-7 needs either a transceiver/protector pair whose ratings overlap with margin, '
  'or the TI enquiry outcome.\n')
p('## 2. DC miswire (TBU-CA065-200 + TISP4070H3BJ), 1 ms (10 ns step), source resistance swept\n')
p('VBR = VDRM x 1.00 at -20 C (worst: breakdown starts at the temperature-derated standoff) and x 1.03 otherwise [VERIFY].\n')
p('| source | T (C) | Rs | Itrig | Vreset | TBU trips | TBU resets | end state | TISP | mean TBU I (last 10 %) | TISP P end |')
p('|---|---|---|---|---|---|---|---|---|---|---|')
cyc = []; STRESS = []
for V in (28.8, 57.0):
    for T in (-20, 25, 70):
        for Rs in (0.5, 50, 200, 1000):
            for itr in (0.2, 0.4):
                for vr in (12.0, 20.0):
                    r = run(lambda t, V=V: V if t > 1e-6 else V * t / 1e-6, 1e-3, Rs, DT=10e-9, T=T, itrig=itr, vreset=vr, vbrk=1.0 if T < 25 else 1.03)
                    if r['resets'] > 1: cyc.append((V, T, Rs, itr, vr, r['resets']))
                    if r['p_tisp'] > 0.1: STRESS.append((V, T, Rs, itr, r['p_tisp'], r['iavg']))
                    p(f"| {V} V | {T} | {Rs} | {itr*1e3:.0f} mA | {vr:.0f} V | {r['trips']} | {r['resets']} | TBU {r['st']} | {'on' if r['ton'] else 'off'} | {r['iavg']*1e3:.1f} mA | {r['p_tisp']:.2f} W |")
p(f'\n**Continuous TISP breakdown conduction (> 0.1 W, TBU not tripped)**: {len(STRESS)} cases: ' + '; '.join(f'{v} V {t} C Rs {rs} Ohm Itrig {i*1e3:.0f} mA -> {pw:.2f} W at {ia*1e3:.0f} mA' for v, t, rs, i, pw, ia in STRESS) + '. Cause: at -20 C the derated standoff (58 V x 0.955 = 55.4 V, VBR assumed = VDRM) is below the 57 V miswire, and the source resistance keeps the current under the TBU trip. This is the VDRM-margin risk the reviewer named; a 64 V-class standoff or a lower miswire target removes it [VERIFY Bourns temperature curve].\n')
p(f'\nCases with repeated TBU reset/trip cycling (> 1 reset in 1 ms): {len(cyc)}' + (': ' + '; '.join(f'{v} V {t} C Rs {rs} Itrig {i*1e3:.0f} mA Vreset {vr:.0f} V ({n})' for v, t, rs, i, vr, n in cyc[:12]) if cyc else '') + '\n')
p('## 3. Surge during a 57 V miswire (latch check)\n')
p('| T (C) | IH | Rs | end state | TISP | mean TBU I | note |'); p('|---|---|---|---|---|---|---|')
for T in (25, 70):
    for ih in (0.15,):
        for Rs in (2.0, 50.0):
            src = lambda t: 57.0 + (surge(500)(t - 100e-6) if t > 100e-6 else 0.0)
            r = run(src, 1e-3, Rs, DT=5e-9, T=T, ih=ih, itrig=0.4)
            p(f"| {T} | {ih} A (x temp) | {Rs} | TBU {r['st']} | {'**on (latched)**' if r['ton'] else 'off'} | {r['iavg']*1e3:.2f} mA | {'TBU holds blocked while 57 V - Vnode > Vreset; TISP current < IH -> off' if not r['ton'] else 'LATCH'} |")
p('\n## 4. Items the model cannot close\n')
p('- THVD2410 +-70 V abs max vs TISP V(BO) 70-78 V (+ L di/dt): needs TI guidance on the transient bus-pin rating (enquiry drafted, not sent).')
p('- dv/dt above 1000 V/us and di/dt above 20 A/us are outside the TISP impulse-breakover test condition (extrapolated rows flagged).')
p('- Temperature coefficients, TBU reset time and reset-voltage spread are assumptions [VERIFY].')
p('- CM surge (both legs to GND) fires both TISPs; DM A-B voltage is then V(BO)_A + VT_B (~ up to ~81 V); the THVD2410 rating for A-B '
  'differential stress must be confirmed.')
p('- Bus contention: THVD2410 driver short-circuit current vs TBU Itrigger 200 mA min - nuisance trip possible; resets when the contention '
  'ends (|V across TBU| < Vreset). Confirm IOS limits from the TI datasheet [VERIFY].')
txt = '\n'.join(out) + '\n'; open(__file__.replace('.py', '.out'), 'w').write(txt); print(txt[:200])
