"""RD-A9-02 candidate schematic (NOT part of the accepted baseline; not linked to svc_pwr / svc_cpu or to any PCB).
RS-485 line protection and termination/bias network for RB, FA and FB, one block per bus:
  PCB A (line side):  terminal leg -> series element S (per leg; option A TBU or option B PTC, both OPEN) -> SMAJ30CA -> B2B
  PCB B (bus side):   THVD2410 + DIP4: pos1 AC termination 120R + 100nF 100V, pos2 AC 604R + 100nF 100V,
                      pos3/pos4 bias resistors DNP by default (weak-bias option 4.7k 2512 analysed, not fitted).
Changes vs A8: RB gets series elements (A8 has none); AC termination replaces DC termination; bias DNP by default.
Evidence: docs/svc100_din_r8/calc/v7_fault_matrix_a9.out. Engineering candidate only - no PASS, no freeze."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
s = Sheet('SVC R8 - A9 candidate V-7: RS-485 series protection + fault-tolerant termination/bias (RB, FA, FB)', 'A9-V7-CAND-1',
          'CNX Smart Solutions Co., Ltd.', paper='A2', project='svc_v7_candidate')
H.s = s
V200 = {'Variant': 'SVC-200 only (DNP on SVC-100)'}
OPT = 'S: option A TBU-CA065-200 class / option B 60 V PTC (C20797/C181348/C194141) - OPEN, footprint per option'
COLW = 330
y = 20
for i, (bus, var) in enumerate((('RB', {}), ('FA', {}), ('FB', V200))):
    X = 20 + i * (COLW + 20)
    P = Placer(s, X, 20, X + COLW, f'{bus}: PCB A line side (terminal -> S -> TVS) | PCB B bus side (THVD2410, DIP, AC term, bias DNP)')
    for leg in 'AB':
        P.put(PTC_, s.ref('F'), f'S_{bus}_{leg} {OPT}', {'1': f'{bus}_{leg}_T', '2': f'{bus}_{leg}'}, FP['F1206'], dict(var))
        TVSb(P, 'SMAJ30CA (kept; coordination per option, see calc)', f'{bus}_{leg}', 'GND', FP['SMA'], **var)
        TPt(P, f'{bus}_{leg}_T')
    P.put(RS485_, s.ref('U'), 'THVD2410DR (open/short/idle-bus failsafe, SLLSF20B 8.3.5)', {'1': f'{bus}_RX', '2': 'GND', '3': f'{bus}_DE', '4': f'{bus}_TX', '5': 'GND', '6': f'{bus}_A', '7': f'{bus}_B', '8': '+3V3'}, FP['SO8'], dict(var))
    C(P, '100nF', '+3V3', 'GND', **var)
    P.put(DIP4_, s.ref('SW'), f'{bus} DIP: 1 AC TERM120 / 2 AC TERM600 / 3 BIAS_A / 4 BIAS_B (DIP >= 50 V non-switching if option B)',
          {'1': f'{bus}_A', '8': f'{bus}_T120', '2': f'{bus}_A', '7': f'{bus}_T600', '3': f'{bus}_A', '6': f'{bus}_BA', '4': f'{bus}_B', '5': f'{bus}_BB'}, FP['DIP4'], dict(var))
    R(P, '120R 0805', f'{bus}_T120', f'{bus}_T120C', FP['R08'], **var)
    C(P, '100nF 100V X7R (AC termination, DC block)', f'{bus}_T120C', f'{bus}_B', FP['C08'], **var)
    R(P, '604R 1% 0805', f'{bus}_T600', f'{bus}_T600C', FP['R08'], **var)
    C(P, '100nF 100V X7R (AC termination, DC block)', f'{bus}_T600C', f'{bus}_B', FP['C08'], **var)
    P.put(R_, s.ref('R'), 'BIAS_A DNP default (option: 4.7k 1W 2512)', {'1': '+3V3', '2': f'{bus}_BA'}, 'Resistor_SMD:R_2512_6332Metric', dict(var), dnp=True)
    P.put(R_, s.ref('R'), 'BIAS_B DNP default (option: 4.7k 1W 2512)', {'1': f'{bus}_BB', '2': 'GND'}, 'Resistor_SMD:R_2512_6332Metric', dict(var), dnp=True)
    for n in (f'{bus}_RX', f'{bus}_TX', f'{bus}_DE'): TPt(P, n)
_PF = Placer(s, 20, 300, 400, 'power flags (candidate sheet only)'); PFLAG(_PF, '+3V3'); PFLAG(_PF, 'GND')
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'candidates', 'a9_v7', 'svc_v7_candidate.kicad_sch')
s.write(out, comments=('Generated from gen/a9_v7_candidate.py - RD-A9-02 candidate, NOT baseline', 'Not linked to any PCB',
                       'PCB fabrication NO-GO / Energizing NO-GO / No production tag', ''))
print('candidate parts', len(s.parts), 'pins', len(s.intended))
