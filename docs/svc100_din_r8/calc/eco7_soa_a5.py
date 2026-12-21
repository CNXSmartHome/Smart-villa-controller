"""ECO-7 (A5) rail switch DMPH6050SSD (DS38774 Rev.1-2) turn-on SOA, Tj, repetition, body diode, dV/dt, turn-off latency.
SOA data used (Fig. 12, Tc = 25 C, single pulse, read from the curve +-30 %): 1 ms line ~47 W, 10 ms ~10 W.
Reviewer rule: do not use the 100 us line for a longer pulse -> the 1 ms line is the envelope for any pulse <= 1 ms.
Tj derating of the SOA power: x (Tj,max - Tc)/(Tj,max - 25) with Tj,max 175 C [VERIFY DS38774 abs max], board/case Tc 85 C (ambient 55 C + 30 K) -> 0.60.
Minus 30 % curve-reading uncertainty -> allowable 1 ms single-pulse power = 47 * 0.60 * 0.70."""
import math
P_ALLOW_1MS = 47 * 0.60 * 0.70
print(f'Allowable (1 ms envelope, derated, -30 % reading): {P_ALLOW_1MS:.1f} W')
# turn-on: P-FET gate pulled to GND through 10k (NPN on), 10k pull-up to source, Cgd 22 nF (ext) + Crss, Cgs 1 uF
for vpl in (1.5, 3.5):            # |V_GS plateau| range [VERIFY Fig. transfer / Qg curve]
    ig = (24.0 - vpl) / 10e3 - vpl / 10e3
    for cgd in (22e-9 * 0.9, 22e-9 * 1.1 + 0.5e-9):
        dvdt = ig / cgd; t = 24.0 / dvdt
        for cl, lab in ((10.1e-6 * 1.1, 'rail caps only (10 uF + 0.1 uF, +10 %)'), (10.1e-6 * 1.1 + 4 * 0.1e-6, '+ TPS4H160 VS decoupling allowance')):
            i = cl * dvdt; p_avg = 12.0 * i; e = p_avg * t
            print(f'  |Vpl| {vpl} V, Cgd {cgd*1e9:4.1f} nF: dV/dt {dvdt/1e3:5.1f} V/ms, ramp {t*1e3:5.2f} ms, {lab}: I {i:4.2f} A, '
                  f'P_avg {p_avg:5.1f} W, E {e*1e3:4.2f} mJ -> {"OK" if p_avg <= P_ALLOW_1MS and t <= 1e-3 else "CHECK"}')
print('Load current during ramp: in A5 the drivers are enabled only after RAIL_OK_x (>= 17.39 V + tD 0.75 ms) -> no output load during ramp')
print('  (A4 case "4 outputs at current limit during ramp" ~90 W would have FAILED the 1 ms envelope; removed by hardware sequencing EN_x).')
print('Repetition: one ramp per arm. FW-A5-5: >= 1 s between arm attempts -> average < 5 mW; thermal accumulation negligible.')
print('  Hardware does not enforce the 1 s; a firmware arm loop at 50 Hz would give ~0.15 W average in the SO-8 -> still within DC rating;')
print('  listed as residual, not a safety hazard (no output ON without commands).')
print('dV/dt turn-on: input transient on 24V_RAIL lifts RAIL_S through the body diode of FET1; the gate follows through Cgs 1 uF -> V_GS ~ 0.')
print('  Output-side transient couples through Cgd: dV_G = dV_out * 22n/(1u+22n) = 2.2 % -> a 30 V step gives 0.65 V < |Vth,min| [VERIFY 1.0 V].')
print('V_GS limits: gate clamped by BZT52C12S (12 V +-5 % class) < V_GS abs max 20 V [VERIFY].')
print('Body diode / reverse: back-to-back -> body diodes are anti-series; at turn-off the inductive coil currents freewheel through the')
print('  output SS110 diodes, not through Q2. Reverse current from outputs toward 24V_RAIL passes the FET2 body diode but is blocked by the FET1 body diode (anti-series).')
for vth in (1.0, 3.0):
    tau = 10e3 * (1e-6 * 1.1 + 22e-9 * 1.1)
    print(f'Turn-off latency (gate pull-up 10k, Cgs+Cgd +10 %, from V_GS -12 V to |Vth| {vth} V): {tau*math.log(12/vth)*1e3:5.1f} ms')
print('  -> rail switch is the second, slower disconnect; first disconnect is the AND gating (ns) + driver IN (us).')
print('  Worst-case second-channel disconnect after last KA_ARM edge = tW(MS2, ~22 ms, V-3) + 27.9 ms ~ 50 ms. Requirement proposal REQ-RS-1: <= 100 ms.')
print('OPEN: Vth/plateau min/max and Crss from DS38774 tables; Tj,max; Fig. 12 re-read with the exact curve; bench B-3.')
