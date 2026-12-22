"""RD-A8-BOM-REVIEW: C9 (+3V3 bulk polymer) vs TPS7B86-Q1 output-capacitor limits and the A8 charge-sharing rule.
Inputs: capacitor list on +3V3 / +5V_BUCK from the committed KiCad 10 A8 netlists (both boards are on one +3V3 via B2B).
Datasheet TI SBVS362 (rev C text: COUT 2.2..200 uF, ESR 1 mOhm..2 Ohm; rev D Rec. Op. table: COUT 2.2..220 uF).
A8 rule (a8_pwr.py value text of C7/C9): C_3V3 >= 5 x C_5V.  MLCC DC-bias derating figures are [ASSUMPTION] - no
vendor DC-bias curve was read this round, so every result below is a screening number, not a PASS."""
X7R_DCBIAS_3V3 = 0.70   # [ASSUMPTION] 10 uF/16 V/0805 X7R keeps ~70 % at 3.3 V
X7R_DCBIAS_0603_100N = 0.90  # [ASSUMPTION]
MLCC_TOL = 0.10; MLCC10_TOL = 0.20   # C141287 is +-20 %

def c3v3(c9, c9_tol=0.20):
    mlcc10 = 2 * 10.0          # pwr C10 + cpu C1 (10 uF each)
    small = 20 * 0.1           # 16 x 100 nF on PCB A + 4 x 100 nF on PCB B
    mx = c9 * (1 + c9_tol) + mlcc10 * (1 + MLCC10_TOL) + small * (1 + MLCC_TOL)
    mn = c9 * (1 - c9_tol) + mlcc10 * (1 - MLCC10_TOL) * X7R_DCBIAS_3V3 + small * (1 - MLCC_TOL) * X7R_DCBIAS_0603_100N
    return mn, c9 + mlcc10 + small, mx

c5_max = 22.0 * 1.10 + 2.2 * 1.10   # C7 22 uF +10 % (no derating = worst case for the rule) + C8 2.2 uF +10 %
print('# C9 / TPS7B86 COUT screening (RD-A8-BOM-REVIEW)\n')
print(f'C_5V worst-case max (C7+C8, +10 %, no DC-bias derating) = {c5_max:.1f} uF -> rule needs C_3V3 min >= {5*c5_max:.0f} uF\n')
print('| C9 option | C_3V3 min | nominal | max | <= 200 uF (rev C text) | <= 220 uF (rev D table) | >= 5 x C_5V |')
print('|---|---|---|---|---|---|---|')
for c9 in (220, 180, 150, 120, 100):
    mn, nom, mx = c3v3(c9)
    print(f'| {c9} uF +-20 % | {mn:.0f} | {nom:.0f} | {mx:.0f} | {"yes" if mx <= 200 else "NO"} | {"yes" if mx <= 220 else "NO"} | {"yes" if mn >= 5*c5_max else "NO"} |')
print('\nResult: the A8 value 220 uF fails the TPS7B86 maximum at nominal already (C9 + C10 + PCB B C1 + 20 x 100 nF).')
print('No single C9 value meets both limits with C7 = 22 uF; a focused power review must change C9 AND C7 (or the rule).')
print('Example screened pair (not approved): C9 120 uF + C7 10 uF ->', end=' ')
c5b = (10 * 1.10 + 2.2 * 1.10); mn, nom, mx = c3v3(120)
print(f'C_5V max {c5b:.1f} uF, rule needs {5*c5b:.0f} uF, C_3V3 min {mn:.0f} / max {mx:.0f} uF -> rule {"met" if mn >= 5*c5b else "NOT met"}, <=200 {"met" if mx <= 200 else "NOT met"}')
print('C7 at 10 uF still needs the LMR51610 output-ripple / loop check (datasheet COUT range) - not done here.')
