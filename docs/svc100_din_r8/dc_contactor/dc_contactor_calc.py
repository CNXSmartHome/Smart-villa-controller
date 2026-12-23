"""RD-A16 DC contactor study: system-cost, 24 V PSU and cabinet-heat model (study only, no quote, no RFQ).
Option A  = 24 V DC (or AC/DC electronic) modular contactor driven directly by the SVC output (TPS4H160B).
Option B  = 24 V DC slim interface relay (6.2 mm) driven by the SVC output + 230 V AC-coil modular contactor.
All prices in THB, [ESTIMATE] unless the report cites a listing. Volume factors per channel part: 5 = 1.00, 100 = 0.85,
500 = 0.75, 1000 = 0.70 [ESTIMATE]. PCBA cost is NOT in this model: the SVC board is identical for A and B (every channel is
already sized for Load A, R8 decision R3), so the PCBA delta is 0 and no saving is counted twice with RD-COST / RD-LITE-500.
Output: dc_contactor_calc.out (markdown tables pasted into R8_DC_CONTACTOR_STUDY.md)."""
import os
H = os.path.dirname(os.path.abspath(__file__))
Q = (5, 100, 500, 1000); VF = {5: 1.00, 100: 0.85, 500: 0.75, 1000: 0.70}
# per-channel part prices @5 (THB) -- see report §4 for the basis of each number
C_AC = 110      # CHINT NCH8-25/20 230 V class; LCSC lists the 230 V 2NO at ~$2.85 -> ~94 THB + freight/duty [ESTIMATE]
R_S = (90, 300)  # generic CN 6.2 mm 24 V DC relay module (low) ... Hongfa 41F-1Z distributor price (high) [ESTIMATE]
C_DC = (220, 520)  # CN AC/DC-coil modular contactor: PO ratio 2 x C_AC (low) ... EU retail of a CN DC24 V modular (high) [ESTIMATE]
C_DC_BRAND = 1499  # Finder 22.32.0.024.4320 RS Thailand single-unit listing (reference only)
LAB = 60        # extra install labour per Option-B channel (2 terminations + 230 V coil loop) [PO illustrative]
PSU = {15: 350, 30: 450, 60: 650}   # 24 V DIN PSU class price (THB) [ESTIMATE]
# coil / load power (W)
P_RELAY = 24 * 0.014        # slim relay coil, 14 mA class
P_DC_HOLD = (1.2, 2.2)      # NCH8-Z <= 1.2 W DC (CHINT page) ... Finder 22.32 2.2 W (datasheet)
P_DC_PULL = (2.2, 5.0)      # pull-in: Finder rated 2.2 W ... ABB ESB40 5 W (datasheet; ESB25 to be read) -> worst case 5 W
P_AC_HOLD = (2.0, 3.0)      # 230 V AC modular contactor coil hold, dissipated in the cabinet [ESTIMATE, NCH8 VA not published]
P_CTRL = {4: 2.5, 6: 3.0}   # SVC-100 / SVC-200 logic incl. Wi-Fi average [ESTIMATE, to measure on Prototype-5]
P_RB = 1.26 * 24            # SVC-200 RoomBus device budget (A2 §8.3) - kept separate
ETA = 0.88                  # 24 V DIN PSU efficiency [ESTIMATE]


def psu_class(w):
    for k in sorted(PSU):
        if w * 1.25 <= k: return k     # 25 % margin
    return max(PSU)


out = []; p = out.append
for ch in (4, 6):
    name = 'SVC-100 (4 outputs)' if ch == 4 else 'SVC-200 (6 outputs, RoomBus devices excluded)'
    p(f'### {name}\n')
    # PSU and heat, all outputs ON
    a_hold = [P_CTRL[ch] + ch * x for x in P_DC_HOLD]; a_peak = P_CTRL[ch] + (ch - 1) * P_DC_HOLD[1] + P_DC_PULL[1]
    a_peak_all = P_CTRL[ch] + ch * P_DC_PULL[1]
    b_24 = P_CTRL[ch] + ch * P_RELAY
    heat_a = [x / ETA for x in a_hold]                                 # all 24 V power ends as heat in the cabinet (PSU loss incl.)
    heat_b = [b_24 / ETA + ch * x for x in P_AC_HOLD]                  # 24 V side + AC coils
    p('| quantity | Option A: DC contactor direct | Option B: slim relay + AC contactor |'); p('|---|---|---|')
    p(f'| 24 V load, all ON (hold) | {a_hold[0]:.1f}–{a_hold[1]:.1f} W | {b_24:.1f} W |')
    p(f'| 24 V peak, one channel pulling in (FW-OUT-4 stagger ≥ 150 ms) | {a_peak:.1f} W | {b_24:.1f} W |')
    p(f'| 24 V peak if all pull in together (stagger lost) | {a_peak_all:.1f} W | {b_24:.1f} W |')
    p(f'| PSU class (25 % margin over the stagger-lost peak) | {psu_class(a_peak_all)} W | {psu_class(b_24)} W |')
    p(f'| Cabinet heat, all ON (coils + PSU loss) | {heat_a[0]:.1f}–{heat_a[1]:.1f} W | {heat_b[0]:.1f}–{heat_b[1]:.1f} W |')
    p(f'| Coil noise | none (electronic / DC coil) | AC coil hum possible (PO field experience) |')
    p(f'| DIN width for the switching parts | {ch} × 1 module (2P 25 A modular, 17.5–18 mm) | {ch} × (1 module + 6.2 mm relay) ≈ {ch * (18 + 6.2):.0f} mm |')
    p('')
    p('| qty (sets) | A: contactors | A: PSU | **A total / set** | B: contactors + relays + labour | B: PSU | **B total / set** | A − B |'); p('|---|---|---|---|---|---|---|---|')
    for q in Q:
        f = VF[q]
        a_c = [ch * x * f for x in C_DC]; a_psu = PSU[psu_class(a_peak_all)] * f
        b_c = [ch * (C_AC + r + LAB) * f for r in R_S]; b_psu = PSU[psu_class(b_24)] * f
        at = [x + a_psu for x in a_c]; bt = [x + b_psu for x in b_c]
        p(f'| {q} | {a_c[0]:.0f}–{a_c[1]:.0f} | {a_psu:.0f} | **{at[0]:.0f}–{at[1]:.0f}** | {b_c[0]:.0f}–{b_c[1]:.0f} | {b_psu:.0f} | **{bt[0]:.0f}–{bt[1]:.0f}** | {at[0]-bt[1]:+.0f} … {at[1]-bt[0]:+.0f} |')
    p(f'\nBranded reference: {ch} × Finder 22.32 24 V AC/DC at the RS Thailand single-unit listing = {ch * C_DC_BRAND:,} THB per set (not used in the totals).\n')
open(os.path.join(H, 'dc_contactor_calc.out'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
