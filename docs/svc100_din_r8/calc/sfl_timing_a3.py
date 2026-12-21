"""A3 logic-level timing model of the System Fault Latch (SFL), keep-alive and Expansion arm latch.
Discrete-time (0.1 ms step) behavioural model of the netlist, not a SPICE run. Gate delays (ns) are below the
step size; the ns-scale PRE/CLR overlap is analysed separately in R8_SCH_A3_VERIFICATION.md §1.
A2 = current schematic (level-sensitive PRE). ECO-1 = proposed edge-triggered release + PG_24V in CLR.
ECO-6 = proposed Expansion local UV latch with explicit re-arm."""
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, os
DT = 0.1; T = np.arange(0, 400, DT)
OUT = os.path.join(os.path.dirname(__file__), '..', 'a3')

def pulses(t, start, stop, period=5.0):
    return ((t >= start) & (t < stop) & (((t - start) % period) < period / 2)).astype(int)

def rc_filter(x, tau=1.0, th=0.5):           # FLT_REL 10k/100nF, threshold model
    y = np.zeros_like(x, dtype=float); v = 0.0; a = DT / tau
    for i, xi in enumerate(x): v += (xi - v) * a; y[i] = v
    return (y > th).astype(int)

def monostable(trig, clr, tw=22.0):
    q = np.zeros_like(trig); rem = 0.0; prev = 0
    for i in range(len(trig)):
        if not clr[i]: rem = 0.0
        elif trig[i] and not prev: rem = tw
        q[i] = 1 if rem > 0 else 0; rem = max(0.0, rem - DT); prev = trig[i]
    return q

def blank(ka_en1, t_b=4.7):                  # KA_DLY_N high (mask) while KA_EN1 has been high < t_b, and while KA_EN1 low
    m = np.ones_like(ka_en1); run = 0.0
    for i, e in enumerate(ka_en1):
        run = run + DT if e else 0.0; m[i] = 1 if run < t_b else 0
    return m

def sim(design, fault, flt_rel, pg24, pg33, ka_arm, kill_n):
    n = len(T); sfl = np.zeros(n, int); ka1 = np.zeros(n, int); ka2 = np.zeros(n, int)
    rel_f = rc_filter(flt_rel); q = 0; m1 = m2 = 0.0; pa = 0; prev_clk = 0; run = 0.0
    for i in range(n):
        fault_n = 1 - fault[i]
        kadly_n = 1 if run < 4.7 else 0
        trip_ok = fault_n | kadly_n
        if design == 'A2':
            clr_n = trip_ok & pg33[i]; pre_n = 1 - (rel_f[i] & fault_n & pg33[i])
            if not clr_n and not pre_n: q = 1        # both low: Q=Qbar=H (non-stable), resolves to PRE after CLR releases
            elif not clr_n: q = 0
            elif not pre_n: q = 1
        else:                                         # ECO-1
            clr_n = trip_ok & pg33[i] & pg24[i]; d = fault_n & pg33[i] & pg24[i]; clk = rel_f[i]
            if not clr_n: q = 0
            elif clk and not prev_clk: q = d
            prev_clk = clk
        sfl[i] = q
        ka_clr = pg24[i] & kill_n[i] & q
        if not ka_clr: m1 = m2 = 0.0
        elif ka_arm[i] and not pa: m1 = m2 = 22.0
        ka1[i] = 1 if m1 > 0 else 0; ka2[i] = ka1[i]
        m1 = max(0, m1 - DT); m2 = max(0, m2 - DT); pa = ka_arm[i]
        run = run + DT if ka1[i] else 0.0
    return dict(FAULT_N=1 - fault, FLT_REL=flt_rel, PG_24V=pg24, SFL_OK=sfl, KA_EN1=ka1, RAIL_ON=ka2)

def plot(name, title, sig):
    fig, ax = plt.subplots(len(sig), 1, figsize=(10, 0.55 * len(sig) + 0.8), sharex=True)
    for a, (k, v) in zip(ax, sig.items()):
        a.step(T, v, where='post', lw=1.2, color='#c0392b' if k in ('SFL_OK', 'KA_EN1', 'RAIL_ON', 'EXP_OUT_EN') else '#1f4e79')
        a.set_ylim(-0.2, 1.3); a.set_yticks([]); a.set_ylabel(k, rotation=0, ha='right', va='center', fontsize=8)
        for s in ('top', 'right', 'left'): a.spines[s].set_visible(False)
    ax[-1].set_xlabel('time (ms)'); fig.suptitle(title, fontsize=10); fig.tight_layout()
    fig.savefig(os.path.join(OUT, name + '.png'), dpi=110); plt.close(fig)

ones = np.ones_like(T, dtype=int); arm = pulses(T, 0, 400); kill = ones.copy()
# S1/S2: release held HIGH, fault occurs at 120 ms, clears at 170 ms
fault = ((T >= 120) & (T < 170)).astype(int); rel = (T >= 20).astype(int)
r = {}
for d in ('A2', 'ECO1'):
    s = sim(d, fault, rel, ones, ones, arm, kill); r[d] = s
    plot(f'TD1_{d}_release_held_fault', f'TD-1 {d}: FLT_REL held HIGH, output fault 120-170 ms (firmware keeps toggling KA_ARM)', s)
# S3: PG_24V dip 150-200 ms, release pulse at 20-40 ms only
rel2 = ((T >= 20) & (T < 40)).astype(int); pg = ones.copy(); pg[(T >= 150) & (T < 200)] = 0
for d in ('A2', 'ECO1'):
    s = sim(d, np.zeros_like(T, dtype=int), rel2, pg, ones, arm, kill); r[d + 'pg'] = s
    plot(f'TD2_{d}_pg24_dip', f'TD-2 {d}: 24 V UV dip 150-200 ms, single release pulse at 20 ms, KA_ARM keeps toggling', s)
# S4: Expansion local 24 V loss 150-220 ms; 3V3 and KA pulses continue; explicit re-arm edge at 300 ms
pg_x = ones.copy(); pg_x[(T >= 150) & (T < 220)] = 0
pulse_x = pulses(T, 0, 400); rearm = ((T >= 300) & (T < 302)).astype(int)
mono = monostable(pulse_x, ones)
def exp(design):
    armed = np.zeros_like(T, dtype=int); q = 1; prev = 0
    for i in range(len(T)):
        if design == 'ECO6':
            if not pg_x[i]: q = 0
            elif rearm[i] and not prev: q = pg_x[i]
            prev = rearm[i]
        armed[i] = q
    out_en = mono & armed & pg_x
    return dict(PG_24V_X=pg_x, KA_PULSE=pulse_x, EXP_REARM=rearm, EXP_ARMED=armed, EXP_OUT_EN=out_en)
for d in ('A2', 'ECO6'):
    plot(f'TD3_{d}_expansion_local_uv', f'TD-3 {d}: Expansion local 24 V lost 150-220 ms, Core 3V3 and KA pulses continue, FW re-arm edge at 300 ms', exp(d))
# verdicts
def at(s, k, t): return int(s[k][int(t / DT)])
print('TD-1 A2   SFL_OK at 200 ms (after fault cleared, release still held):', at(r['A2'], 'SFL_OK', 200), '-> 1 = automatic re-arm')
print('TD-1 ECO1 SFL_OK at 200 ms:', at(r['ECO1'], 'SFL_OK', 200), '-> 0 = stays tripped until a new FLT_REL rising edge')
print('TD-2 A2   KA_EN1 at 230 ms (after 24 V recovery):', at(r['A2pg'], 'KA_EN1', 230), '-> 1 = outputs re-armed automatically')
print('TD-2 ECO1 KA_EN1 at 230 ms:', at(r['ECO1pg'], 'KA_EN1', 230), '-> 0 = explicit re-arm required')
e2 = exp('A2'); e6 = exp('ECO6')
print('TD-3 A2   EXP_OUT_EN at 250 ms:', int(e2['EXP_OUT_EN'][2500]), '| ECO6 at 250 ms:', int(e6['EXP_OUT_EN'][2500]), '| ECO6 at 320 ms:', int(e6['EXP_OUT_EN'][3200]))
