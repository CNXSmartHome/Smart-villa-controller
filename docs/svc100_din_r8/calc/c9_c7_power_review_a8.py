"""C9/C7 focused power review (reviewer disposition on d72a7be). Screening arithmetic, not a PASS.
Sources (read 2026-12-22): TPS7B86-Q1 SBVS362D (Oct 2025, latest found on ti.com - 'Rev E' not found, [VERIFY]):
  ROC COUT 2.2..220 uF, ESR 1 mOhm..2 Ohm, CIN 0.1 (min) / 1 uF (typ), IOUT 0..500 mA, dropout 630 mV @ 500 mA (JLC listing).
LMR51610 SLUSEY1B: LMR51610XDBVR = 400 kHz PFM; high-side peak current limit 1.25/1.6/1.95 A; inductor Isat must exceed
  the peak current limit; input cap 2.2 uF+, 2x VIN rating. FNR6045S220MT: 22 uH, Isat 2.0 A, Irms 2.2 A (JLC C168080).
ESP32-S3 RF TX 802.11b peak 340 mA @3.3 V (Espressif table, as reproduced by a 3rd-party page - [VERIFY] Espressif v1.x).
A8 netlist: +3V3 loads = ESP32-S3 module, 3x THVD2410, ~45 logic/supervisor ICs, 2x TCA9555; C_5V = C7 + C8."""
VIN_MAX, VIN_NOM, V5, V33 = 28.8, 24.0, 5.1, 3.3
F_SW, L, ISAT = 400e3, 22e-6, 2.0
print('# C9/C7 focused power review - screening\n')
# ---- 1. buck inductor / current limit
D = V5 / VIN_MAX
dIL = (VIN_MAX - V5) * D / (L * F_SW)
print(f'1. Buck: D = {D:.3f} at 28.8 V, inductor ripple {dIL:.2f} A p-p. LMR51610 peak current limit max 1.95 A vs '
      f'FNR6045S220MT Isat 2.0 A -> margin {100 * (ISAT / 1.95 - 1):.1f} % at 25 C; Isat over temperature [VERIFY vendor curve] -> **OPEN, tight**.')
# ---- 2. 3V3 load budget
loads = [('ESP32-S3 TX burst (802.11b peak)', 0.340), ('3x THVD2410 transmitting into 54 ohm (~37 mA load + ~5 mA Icc each) [ESTIMATE]', 3 * 0.042),
         ('logic + supervisors + 2x TCA9555 + LEDs [ESTIMATE]', 0.035)]
tot = sum(i for _, i in loads)
print('\n2. +3V3 peak budget (coincident worst case):')
for n, i in loads: print(f'   - {n}: {i*1000:.0f} mA')
print(f'   = {tot*1000:.0f} mA vs TPS7B86 IOUT max 500 mA -> ' + ('**exceeds ROC if all coincide**' if tot > 0.5 else 'inside') +
      '; with one bus transmitting: ' + f'{(0.340 + 0.042 + 0.035)*1000:.0f} mA')
for c9 in (220e-6, 120e-6):
    for t in (1e-3, 5e-3):
        dv = max(tot - 0.5, 0) * t / (c9 * 0.8)
        print(f'   holdup if LDO limited at 500 mA: C9 {c9*1e6:.0f} uF (-20 %), {t*1e3:.0f} ms burst -> droop {dv*1000:.0f} mV')
# ---- 3. LDO thermal
for i in (0.25, 0.42, 0.52):
    p = (V5 - V33) * i
    print(f'3. LDO dissipation at {i*1000:.0f} mA: {p:.2f} W -> Tj rise {p*29.7:.0f} C (KVU RthJA 29.7 C/W [VERIFY layout]); at Ta 70 C inside enclosure Tj {70+p*29.7:.0f} C (max 150)')
print(f'   LDO headroom: VIN 5.1 V - dropout 0.63 V = {5.1-0.63:.2f} V >= 3.3 V OK')
# ---- 4. C7 10 uF buck output ripple / LDO input
for c7, der in ((22e-6, 0.85), (10e-6, 0.80)):
    ce = c7 * der + 2.2e-6 * 0.85
    vr = dIL / (8 * F_SW * ce)
    print(f'4. C7 {c7*1e6:.0f} uF X7R (DC-bias {der:.0%} at 5 V [ASSUMPTION]) + C8 2.2 uF: ripple ~{vr*1000:.0f} mV p-p (PFM light load: larger, bursts) ; '
          'LMR51610 internal-compensation COUT range for 5 V [VERIFY datasheet table] -> **OPEN**')
# ---- 5. TPS7B86 COUT + OVP charge sharing
def c33(c9, tol=0.2):
    mlcc = 2 * 10e-6; small = 20 * 0.1e-6
    return (c9 * (1 - tol) + mlcc * 0.9 * 0.7 + small * 0.9 * 0.9, c9 + mlcc + small, c9 * (1 + tol) + mlcc * 1.1 + small * 1.1)
print('\n5. TPS7B86 COUT and A8 rule C_3V3 >= 5 x C_5V:')
print('| C9 | C7 | C_3V3 min / nom / max (uF) | <= 220 uF (SBVS362D ROC) | <= 200 uF (older text) | C_5V max (uF) | rule met |')
print('|---|---|---|---|---|---|---|')
for c9 in (220e-6, 150e-6, 120e-6, 100e-6):
    for c7 in (22e-6, 10e-6):
        mn, nom, mx = c33(c9); c5 = (c7 + 2.2e-6) * 1.1
        print(f'| {c9*1e6:.0f} | {c7*1e6:.0f} | {mn*1e6:.0f} / {nom*1e6:.0f} / {mx*1e6:.0f} | {"yes" if mx <= 220e-6 else "NO"} | {"yes" if mx <= 200e-6 else "NO"} | {c5*1e6:.1f} | {"yes" if mn >= 5 * c5 else "NO"} |')
print('\n6. ESR window 1 mOhm..2 Ohm: polymer 18-34 mOhm and X7R MLCC ~3-10 mOhm in parallel -> inside [VERIFY total ESR at 100 kHz].')
print('7. Candidate parts (JLC DB 2026-12-22): KEMET A768EB127M1DLAE034 C1517637 120 uF 20 V polymer 34 mOhm D6.3x6, 2000 h @125 C, 749 pcs '
      '(footprint CP_Elec_6.3x7.7 -> 6.3x6 class land pattern change, placement check); C7 10 uF 16 V X7R 1206: GCM31CR71C106KA64L C126600 (20,485 pcs).')
print('\nScreening verdict: C9 120 uF + C7 10 uF stays a CANDIDATE. Open: LMR51610 COUT/compensation table, inductor Isat vs temperature,')
print('3V3 coincident peak > 500 mA (needs measured ESP32-S3 + bus profile or a firmware transmit-coincidence limit), PFM ripple/burst at light load,')
print('LDO thermal on the real layout, polymer life at enclosure temperature, transient load-step simulation/measurement.')
