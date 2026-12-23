"""RD-MODULE-01 cost comparison (study only). Architectures:
 A  R8 baseline (PCB A + PCB B, B2B 2x36 THT)                       - from cost_down/cost_summary.json (current BOM, no ECO-PWR-1/V-7)
 B  Single PCB (B2B removed, needs 8M housing)                      - RD-COST-04 deltas
 C  Universal carrier: PCB A becomes the carrier (power, outputs, safety logic unchanged, SMT);
    PCB B replaced by a plug-in ESP32-S3-DevKitC-1-N8 on 2 x 1x22 sockets; RS-485 on a CNX protection daughter module;
    5 V buck as MORNSUN K7805MT-1000R4 module; optional opto DI.
Prices: LCSC / distributor listings Dec 2026 where found, else [ESTIMATE]. THT joints at the JLC hand-solder rate $0.0173."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(H, '..', 'cost_down', 'cost_summary.json')))
Q = (5, 100, 500, 1000); SC = {5: 1.337, 100: 1.0, 500: 0.855, 1000: 0.795}; J = 0.0173
DEVKIT = {5: 39.90, 100: 18.75, 500: 15.39, 1000: 15.13}     # LCSC C20438410 (1+ / 392+ / 1176+), Future 75+ for @100
WROOM = 3.10; CPU_SIDE = 0.60                                 # WROOM + USB-C/ESD/buttons/LED/strap parts that the DevKit already carries [ESTIMATE]
PCB_B = {5: 5.0, 100: 1.00, 500: 0.62, 1000: 0.55}            # A8 estimate for PCB B
B2B_PARTS = 1.32; B2B_JOINTS = 144; SOCKET = 2 * 0.25; SOCKET_JOINTS = 44
RS485_MOD = 0.90                                              # per channel: daughter PCB + 2 x 1x6 header pair + 12 THT joints [ESTIMATE]
K78 = 1.00; BUCK_BLOCK = 0.86                                 # K7805MT-1000R4 (distributor 0.62-1.14) vs LMR51610 block (BOM)
OPTO_DI = 5 * (0.05 + 0.01)                                   # EL3H7 C32565 + resistor per input, 5 inputs (SVC-100)
out = []; p = out.append
p('| qty | A: R8 PCBA | B: single PCB | C: carrier + modules | C − A | C with isolated TD301D485H-A instead of CNX module |')
p('|---|---|---|---|---|---|')
for v, nrs in ((100, 2), (200, 3)):
    p(f'| **SVC-{v}** | | | | | |')
    for q in Q:
        a = S[str(v)][str(q)][0]
        b = a - (B2B_PARTS * SC[q] + B2B_JOINTS * J + 0.12)
        c = (a + DEVKIT[q] - (WROOM + CPU_SIDE) * SC[q] - PCB_B[q] - B2B_PARTS * SC[q] - B2B_JOINTS * J
             + SOCKET * SC[q] + SOCKET_JOINTS * J + nrs * RS485_MOD * SC[q] + (K78 - BUCK_BLOCK) * SC[q] + OPTO_DI * SC[q]
             + 3.0 * 3 / q)                                   # 3 new unique extended parts (DevKit, K78, socket) feeder fee
        c_iso = c - nrs * RS485_MOD * SC[q] + nrs * (3.02 - 0.85) * SC[q]
        p(f'| {q} | {a:.2f} | {b:.2f} | {c:.2f} | {c-a:+.2f} | {c_iso:.2f} |')
txt = '\n'.join(out) + '\n'; open(os.path.join(H, 'module_cost.out'), 'w').write(txt); print(txt)
