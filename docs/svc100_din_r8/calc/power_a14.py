"""RD-A14-02 (IR-PWR-03..06): ECO-PWR-1 worst-case closure work.
1. IR-PWR-03  F2 (Littelfuse 0466.500) vs SMBJ6.0A-Q on +5V_BUCK for a buck high-side short, swept over source type,
              bulk-capacitor ESR, short resistance, TVS breakdown and fuse I2t tolerance (time-domain model).
2. IR-PWR-04  clamp response budget recomputed from the post-sharing voltage (3.559 V) incl. eFuse overshoot / fast-trip.
3. IR-PWR-05  L1 selection per LMR51610 data sheet (33 uH, Isat > high-side peak limit max).
4. IR-PWR-07  (new) TPS26624 UVLO/OVP pin stress if +5V_BUCK is not clamped (TVS open double fault).
Data used (manufacturer): Littelfuse 466 0.5 A: cold R 0.248 Ohm, nominal melting I2t 0.006 A2s, 300 % <= 0.2 s.
TPS2662: ILIM 7.5 k -> 0.83/0.88/0.91 A, fast-trip 1.6 A typ (no min/max), delay 0.22 us (dV >= 2.6 V) / 1.5 us (dV = 2 V),
UVLO/OVP/dVdT/ILIM abs max 5 V, OVP thresholds 1.18-1.23 V. LMR51610: HS peak limit 1.25/1.6/1.95 A, fsw 340-460 kHz.
Assumptions are marked [ASSUMED] and are NOT closed by this model."""
import itertools, math
out = []
p = out.append

# ---------------------------------------------------------------- 1. F2 / TVS coordination
F2_R = 0.248; I2T_NOM = 0.006
L1_L, L1_SAT, L1_DCR = 33e-6, 2.4, 0.126      # FNR8040S330MT candidate (Isat 2.4 A from listing [VERIFY data sheet])
C_BULK = 220e-6 * 0.8                          # -20 %
VBR_LIST = (6.67, 7.37); RD = (10.3 - 7.0) / 58.3   # SMBJ6.0A: VC 10.3 V @ 58.3 A [ASSUMED generic SMBJ6.0A table; Bourns PDF not reachable]
C_OUT = 22e-6 + 2.2e-6                          # C7 + C8 on +5V_BUCK

def sim(vpsu, r_src, i_lim, esr, r_hs, vbr, i2t_melt, t_end=0.5, lsat_factor=0.2):
    dt = 20e-9; t = 0.0
    vc = vpsu            # bulk cap charged
    il = 0.9             # load current at fault instant
    vo = 5.0
    i2t = 0.0; e_tvs = 0.0; p_tvs_max = 0.0; i_pk = 0.0; vo_max = 0.0
    while t < t_end:
        # source into bulk node (current limited PSU)
        i_src = (vpsu - vc) / r_src
        if i_lim is not None: i_src = max(min(i_src, i_lim), 0.0)
        # inductor branch: bulk -> ESR -> F2 -> shorted HS -> L1 -> +5V_BUCK node
        L = L1_L if abs(il) < L1_SAT else L1_L * lsat_factor
        di = (vc - il * (esr + F2_R + r_hs + L1_DCR) - vo) / L
        il += di * dt
        vc += (i_src - il) / C_BULK * dt
        i_tvs = max((vo - vbr) / RD, 0.0)
        vo += (il - i_tvs - 0.0) / C_OUT * dt
        i2t += il * il * dt
        e_tvs += vo * i_tvs * dt; p_tvs_max = max(p_tvs_max, vo * i_tvs); i_pk = max(i_pk, il); vo_max = max(vo_max, vo)
        t += dt
        if i2t >= i2t_melt: return dict(melt=t, ipk=i_pk, e=e_tvs, ptvs=p_tvs_max, vo=vo_max)
        if t > 2e-3 and i_lim is not None and abs(il) <= i_lim * 1.01 and abs(di) < 1:  # settled into the PSU limit: extrapolate
            rest = (i2t_melt - i2t) / (il * il) if il > 0.05 else math.inf
            return dict(melt=t + rest, ipk=i_pk, e=e_tvs + vo * i_tvs * min(rest, 3600), ptvs=p_tvs_max, vo=vo_max, steady=il)
    return dict(melt=math.inf, ipk=i_pk, e=e_tvs, ptvs=p_tvs_max, vo=vo_max)

def tvs_cap(t):  # SMB 600 W at 1 ms (10/1000); generic 1/sqrt(t) derating of peak power with duration [ASSUMED]
    return 600.0 * math.sqrt(1e-3 / max(t, 1e-6))

p('# RD-A14-02 ECO-PWR-1 worst-case closure (model output)\n')
p('## 1. IR-PWR-03: F2 0466.500 vs SMBJ6.0A-Q, buck high-side short\n')
p('Path: 24V_RAIL bulk (220 uF -20 %) -> ESR -> F2 (0.248 Ohm cold) -> shorted HS switch -> L1 33 uH (Isat 2.4 A, 20 % L above Isat '
  '[ASSUMED]) -> +5V_BUCK clamped by SMBJ6.0A (VBR 6.67-7.37 V, Rd 0.057 Ohm). Fuse "opens" when the integral of i^2 reaches the melting I2t '
  '(nominal 0.006 A2s, swept x0.5 and x2 for tolerance and clearing [ASSUMED band]). PSU modelled as stiff (Rsrc 0.05 Ohm) or as a current-limited DIN PSU.\n')
p('| PSU | ESR bulk | R short | VBR | I2t | F2 melts at | i peak | +5V_BUCK max | TVS energy | TVS peak P / capability at that time | result |')
p('|---|---|---|---|---|---|---|---|---|---|---|')
worst = []
for (pname, vpsu, rsrc, ilim), esr, rhs, vbr, k in itertools.product(
        [('stiff 24 V', 24.0, 0.05, None), ('28.8 V stiff', 28.8, 0.05, None), ('DIN PSU 2.5 A CC', 24.0, 0.05, 2.5 * 1.5), ('small PSU 0.63 A CC', 24.0, 0.05, 0.63 * 1.3)],
        (0.05, 0.5, 1.5), (0.02, 0.2), VBR_LIST, (0.5, 1.0, 2.0)):
    r = sim(vpsu, rsrc, ilim, esr, rhs, vbr, I2T_NOM * k)
    ok_t = r['melt'] < 0.2
    cap = tvs_cap(r['melt']) if r['melt'] < math.inf else 0
    ok_p = r['ptvs'] < tvs_cap(min(r['melt'], 1.0)) if r['melt'] < math.inf else False
    worst.append((r['melt'], pname, esr, rhs, vbr, k, r))
    if k == 2.0 or pname.startswith('small') or esr == 1.5:
        p(f"| {pname} | {esr} | {rhs} | {vbr} | x{k} | {r['melt']*1e3:.3f} ms | {r['ipk']:.1f} A | {r['vo']:.2f} V | {r['e']*1e3:.1f} mJ | "
          f"{r['ptvs']:.0f} W / {cap:.0f} W | {'OK' if ok_t and ok_p else 'CHECK'} |")
worst.sort(key=lambda x: -x[0])
w = worst[0]
p(f"\nSlowest case: {w[1]}, ESR {w[2]} Ohm, Rshort {w[3]} Ohm, VBR {w[4]} V, I2t x{w[5]} -> F2 melts at {w[0]*1e3:.2f} ms, TVS energy {w[6]['e']*1e3:.1f} mJ.")
p('Mechanism: in every case the fuse is opened by the **bulk-capacitor dump** within the first few hundred microseconds, '
  'not by the PSU. A current-limited PSU therefore does not stretch the clearing time as long as the bulk capacitor is charged and its ESR '
  'stays below ~1.5 Ohm (aged electrolytic). +5V_BUCK stays below ~10-11 V, so LMR51610 FB <= 11 x 13/81 = 1.8 V (< 5.5 V abs max).')
p('Not closed by the model: real 0466.500 clearing I2t and arc time at 24-29 V (Littelfuse gives nominal melting I2t only), SMBJ6.0A-Q '
  'pulse-power curve (Bourns data sheet not reachable from here), L1 saturation shape, double fault "bulk capacitor open + small PSU" '
  '(then the PSU limit alone must open F2: 0.8 A = 160 % of rating -> no guaranteed opening time; TVS sees ~6 W continuous).\n')

# ---------------------------------------------------------------- 2. clamp budget
p('## 2. IR-PWR-04: 3V3 clamp response budget (LT3086 shorted IN-OUT)\n')
C3 = 245e-6; V0 = 3.559; VMAX = 3.6; dQ = C3 * (VMAX - V0)
p(f'Start {V0} V (after charge sharing, A13 corrected - A13 used 3.541 V by mistake); C3 min effective {C3*1e6:.0f} uF; charge to 3.6 V = {dQ*1e6:.1f} uC.')
p('| eFuse current model | time from 3.559 V to 3.6 V |')
p('|---|---|')
cases = [('ILIM max 0.91 A (TI table, 7.5 k), no overshoot', [(0.91, 1)]),
         ('1.8 A (fast-trip upper, Fig. 7-19) for 1.5 us, then 0.91 A', [(1.8, 1.5e-6), (0.91, 1)]),
         ('1.8 A for 5 us [ASSUMED: VIN-VOUT ~1.5 V < 2 V, delay not specified], then 0.91 A', [(1.8, 5e-6), (0.91, 1)])]
for name, seg in cases:
    q = 0; t = 0
    for i, d in seg:
        if q + i * d >= dQ: t += (dQ - q) / i; break
        q += i * d; t += d
    p(f'| {name} | **{t*1e6:.1f} us** |')
p('\nResult: the analog clamp (TLV431 + AO3401A shunt, <= 3.4 A through 1 Ohm) must be conducting > 1.8 A within **~6 us** of the fault in the '
  'worst bounded case, ~11 us without overshoot. A13 quoted 17 us - corrected. The TPS3700 OV path (tPHL 18 us at 10 mV overdrive) is too slow '
  'to be the primary limiter; it is the latching second line. Clamp response is still **OPEN**: needs a transient simulation with vendor models '
  'or a bench test (not authorised).\n')

# ---------------------------------------------------------------- 3. L1
p('## 3. IR-PWR-05: L1 selection (LMR51610, 5 V, 400 kHz)\n')
vin_max, vout = 32.0, 5.25
for L in (22e-6, 33e-6):
    for f in (340e3,):
        di = vout * (vin_max - vout) / (vin_max * L * 0.8 * f)
        p(f'- L = {L*1e6:.0f} uH (-20 %), f = {f/1e3:.0f} kHz, VIN {vin_max} V: ripple {di:.2f} A p-p, peak at 0.91 A load {0.91+di/2:.2f} A.')
p('- TI Table 8-1 (400 kHz, 5 V, 1 A): **33 uH**, COUT 22 uF/25 V; design example picked 1.5 A RMS / 2.5 A saturation. '
  'Isat must exceed the HS peak current limit, **1.95 A max**.')
p('- Present FNR6045S220MT (22 uH, Isat 2 A): inductance below the TI value and Isat only 2.6 % above 1.95 A -> replace.')
p('- Candidates (listing data, data sheets to verify Isat definition and temperature): **FNR8040S330MT C168133** (Changjiang, 33 uH, 126 mOhm, '
  '2.4 A / 2 A listing) - same family as today; Sumida CDRH8D43NP-330NC C140607 (Isat 2.2 A, +-30 %); Sunlord SWPA8040S330MT C83467 '
  '(Isat 2.05 A - margin too thin). Footprint grows 6 x 6 -> 8 x 8 mm (layout impact in A15).\n')

# ---------------------------------------------------------------- 4. eFuse pin stress
p('## 4. IR-PWR-07 (new): TPS26624 UVLO/OVP pins if +5V_BUCK is not clamped\n')
k_uvlo = (6.04 + 20.5) / (73.2 + 6.04 + 20.5); k_ovp = 20.5 / (73.2 + 6.04 + 20.5)
for v in (5.25, 10.3, 24.0, 28.8):
    p(f'- +5V_BUCK {v} V: UVLO pin {v*k_uvlo:.2f} V, OVP pin {v*k_ovp:.2f} V (abs max 5 V, recommended 0-4 V)')
p(f'- UVLO pin exceeds 5 V above {5/k_uvlo:.1f} V on +5V_BUCK: only in the double fault "HS short + TVS open". OVP fires at 5.74-5.98 V within '
  '~5 us and the eFuse blocks, but the UVLO pin itself is overstressed. Options for review: (a) accept as double fault, (b) add a low-leakage '
  'clamp on EF_UVLO, (c) re-scale with a separate UVLO divider. Not changed in A14 (needs focused review).')
open(__file__.replace('.py', '.out'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
