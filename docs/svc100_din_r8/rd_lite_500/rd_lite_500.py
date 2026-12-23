"""RD-LITE-500: SVC-100 Lite single-PCB feasibility vs a PCBA target of 500 THB ($15.15 at 33 THB/USD).
Study only, parallel to A16; baseline and Prototype-5 untouched. Nothing here is a quote.
Inputs: A15 variant manifest (Lite FIT set), cost_down/cost_down.py fee + joint model, committed PCBs for footprint area.
Scenarios
  S0  Lite on the R8 two-board platform (A15 ECO-VAR-1 manifest)                     = reference
  S1  Common 4-layer single PCB for all variants (99 x 81.5 mm, PCB A outline), Lite = assembly variant
  S2  Dedicated Lite 4-layer PCB, smaller outline (area from Lite footprint area at the S1 placement density)
Levers (exact BOM delta, applied on top of S1/S2 where marked) and mandatory ECO adds are listed in the report.
Every price is Unit@100 x SC[q]; SC[3000], PCB[3000], fees @3000 are [ESTIMATE] extrapolations.
Output: R8_RD_LITE_500.md (same folder)."""
import csv, os, re, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); DOC = os.path.dirname(H); ROOT = os.path.abspath(os.path.join(DOC, '../..'))
src = open(os.path.join(DOC, 'cost_down/cost_down.py')).read().split('out = []')[0]
ns = {'__file__': os.path.join(DOC, 'cost_down/cost_down.py')}; exec(src, ns)
joints, THT = ns['joints'], ns['THT']
sys.path.insert(0, os.path.join(ROOT, 'hardware/kicad/r8_claude/gen')); import pcbparse
USD_THB = 33.0; TARGET = 500 / USD_THB
Q = (5, 100, 500, 1000, 3000)
SC = dict(ns['SC']); SC[3000] = 0.74                                  # [ESTIMATE] extrapolated volume factor
PCBSET = dict(ns['PCB']); PCBSET[3000] = 1.50                         # PCB A + B 4L ENIG per set [ESTIMATE]
STACK = dict(ns['STACK']); STACK[3000] = 0.09
ENC = dict(ns['ENC']); ENC[3000] = 3.4; SHIP = dict(ns['SHIP']); SHIP[3000] = 1300.0; TEST = dict(ns['TEST']); TEST[3000] = 0.7
PLUG_PIN = {q: ns['PLUGS'][100][q] / 40 for q in ns['PLUGS'][100]}; PLUG_PIN[3000] = 0.95 / 40
PACK = {5: 1.0, 100: 0.45, 500: 0.35, 1000: 0.30, 3000: 0.25}       # box, label, manual sheet [ESTIMATE]
AREA_AB = 99 * 81.5 + 99 * 35.7                                       # current PCB A + PCB B outline, mm2


def pcb_cost(q, area, boards=1):
    """fixed 10 % of the A+B set per board + 80 % of the set scaled by area [ESTIMATE model]"""
    return PCBSET[q] * (0.10 * boards + 0.80 * area / AREA_AB)


rows = [r for r in csv.DictReader(open(os.path.join(DOC, 'a15/variants/R8_A15_VARIANT_MANIFEST.csv')))]
LITE = {(r['Board'], r['Ref']): r for r in rows if r['SVC-100-LITE'] == 'FIT'}
ALL200 = {(r['Board'], r['Ref']): r for r in rows if r['SVC-200'] == 'FIT'}
p100 = lambda r: float(r['Unit@100'] or 0)
is_tht = lambda r: any(t in r['Footprint'] for t in THT)

# footprint area (pad bbox + 1.2 mm) for density / outline estimate
area = {}
for b in ('pwr', 'cpu'):
    for ref, d in pcbparse.footprints(open(os.path.join(ROOT, f'hardware/kicad/r8_claude/svc_{b}.kicad_pcb')).read()).items():
        if not d['pads']: continue
        xs = [p[1] for p in d['pads']]; ys = [p[2] for p in d['pads']]
        a = (max(xs) - min(xs) + 1.2) * (max(ys) - min(ys) + 1.2)
        if 'ESP32' in d['lib']: a = 18 * 25.5
        if 'KF2EDG' in d['lib']: a *= 1.6
        area[(b, ref)] = a
B2B = [('cpu', 'J2'), ('pwr', 'J8')]
a200 = sum(area.get(k, 0) for k in ALL200 if k not in B2B); alite = sum(area.get(k, 0) for k in LITE if k not in B2B)
DENS = a200 / (99 * 81.5)
DENS_A = sum(area.get(k, 0) for k in ALL200 if k[0] == 'pwr' and k not in B2B) / (99 * 81.5)   # today's PCB A                                              # S1: SVC-200 parts on one 99 x 81.5 board
AREA_S1 = 99 * 81.5; AREA_S2 = max(alite / DENS, 99 * 45); W2 = 99; H2 = AREA_S2 / W2
# S2 outline rounded up to 5 mm and never below what the terminals + ESP32 antenna edge need [ESTIMATE]
H2 = max(55.0, 5 * -(-H2 // 5)); AREA_S2 = W2 * H2


def build(keys, q, area_mm2, boards, extra_parts=0.0, extra_tht_j=0, remove_tht_j=0, ext_delta=0, setup_boards=None, stack=True):
    rs = [LITE[k] for k in keys]
    parts = (sum(p100(r) for r in rs) + extra_parts) * SC[q]
    ext = {r['LCSC'] for r in rs if r['Src'] != 'B' and r['LCSC']}
    js = sum(joints(r) for r in rs if not is_tht(r)); jt = sum(joints(r) for r in rs if is_tht(r)) + extra_tht_j - remove_tht_j
    sb = setup_boards or boards
    fee = 3.0 * (len(ext) + ext_delta) / q
    smt = (8.0 * sb + 0.0017 * js * q) / q
    tht = ((3.5 * sb if jt > 0 else 0) + 0.0173 * jt * q) / q
    pcb = pcb_cost(q, area_mm2, boards) + (STACK[q] if stack else 0)
    return dict(parts=parts, fee=fee, smt=smt, tht=tht, pcb=pcb, pcba=parts + fee + smt + tht + pcb, ext=len(ext) + ext_delta, js=js, jt=jt)


base_keys = list(LITE)
single_keys = [k for k in base_keys if k not in B2B]
# ---- levers: exact BOM deltas (refs, @100 price delta) -------------------------------------------------------------
USB_NEW = 0.0975   # HRO TYPE-C-31-M-12 C165948 (A14-04 schematic already; manifest BOM line still USB4105)
RTC_REFS = [('cpu', 'U3'), ('cpu', 'Y1'), ('cpu', 'C5'), ('cpu', 'D3'), ('cpu', 'R9')]
LEVERS = [
    ('L1', 'USB-C J1 = HRO TYPE-C-31-M-12 (A14-04, baseline correction, not a new change)', 'cpu J1 USB4105 $0.45 → C165948 $0.0975', -(0.45 - USB_NEW), 0, 0),
    ('L2', 'Terminals J1/J2/J4 pin-in-paste reflow instead of hand solder', '24 THT joints → reflow; assembler capability [OPEN]', 0.0, -24, 0),
    ('L3', 'RTC option DNP on Lite (time from NTP; no offline clock)', 'U3, Y1, C5, D3, R9 DNP (−$0.424 @100), −2 extended feeders', -sum(p100(LITE[k]) for k in RTC_REFS), 0, -2),
    ('L4', 'TPS4H160B from a Thai/CN distributor at volume', 'same MPN, price $2.60 → ≈ $1.95 @100 [ESTIMATE, no quote]', -0.65, 0, 0),
    ('L5', 'Logic consolidation G1 (U34 + U35 → 1 × SN74LVC2G14)', 'only consolidation accepted in RD-COST; −1 part, same feeder count', -0.04 + 0.04 * 0.5, 0, 0),
]
MANDATORY = [
    ('M1', 'ECO-VAR-1 R30/R31 (A15)', '+2 × 0603 100k, basic', 0.004),
    ('M2', 'ECO-PWR-1 (LT3086 + TPS26624 + SP-caps + SMBJ6.0A-Q + 50 V C7), if accepted by the reviewer', '+≈ $4.6 @500 per RD-COST (= +$5.38 @100 equivalent)', 4.6 / 0.855),
]
out = []; p = out.append
p('# RD-LITE-500 — SVC-100 Lite single-PCB study vs a 500 THB PCBA target (generated by `rd_lite_500/rd_lite_500.py`)\n')
p(f'Target: PCBA ≤ **500 THB = ${TARGET:.2f}** at 33 THB/USD. Study only; A15 baseline, Prototype-5 (Standard, fully populated) and every safety requirement '
  'unchanged. ESP32, 4 outputs, DI, water pulse, independent inhibit, keep-alive, SFL, OVP and short protection are kept in every scenario. '
  'All prices = manifest Unit@100 × volume factor; @3000 values and PCB/enclosure/test/pack costs are **[ESTIMATE]**; no quote, no RFQ sent.\n')
p('## 1. Scenarios and outline\n')
p(f'- Footprint area (pad bbox, B2B excluded): SVC-200 set {a200:.0f} mm², Lite set {alite:.0f} mm². '
  f'S1 places the SVC-200 set on one 99 × 81.5 mm board (density {DENS:.2f} of one side). '
  f'S2 Lite at the same density → {alite/DENS:.0f} mm² → outline **99 × {H2:.0f} mm** (rounded, ≥ 55 mm for terminals + ESP32 antenna edge) [ESTIMATE, no layout].')
p('- S1 feasibility is not proven: one board must carry the full SVC-200 set at a placement density of ' + f'{DENS:.2f} vs {DENS_A:.2f} on today\'s PCB A (≈ {DENS/DENS_A:.1f}×), ' + ' keep E12 antenna clearance and the 24 V / output creepage. It is a platform change (R9-class), so it cannot precede Prototype-5.')
p('- Removing the B2B (S1, S2) deletes cpu J2 + pwr J8 (2 × 72 THT joints) and the stack hardware. The CPU_PRESENT inputs (today from B2B pins) must be '
  'redesigned so that "CPU section absent / partly connected" still trips — kept fitted here, **focused review RL-R1** (constraint: no reduction of CPU_PRESENT protection).\n')
res = {}
for q in Q:
    s0 = build(base_keys, q, AREA_AB, 2)
    s1 = build(single_keys, q, AREA_S1, 1, stack=False)
    s2 = build(single_keys, q, AREA_S2, 1, stack=False)
    res[q] = (s0, s1, s2)
p('## 2. PCBA cost per scenario (no levers, no mandatory ECO)\n')
p('| qty | S0 two-board Lite | S1 common single PCB | S2 dedicated Lite PCB | S2 parts / fees / SMT / THT / PCB |'); p('|---|---|---|---|---|')
for q in Q:
    s0, s1, s2 = res[q]
    p(f'| {q} | {s0["pcba"]:.2f} | {s1["pcba"]:.2f} | {s2["pcba"]:.2f} | {s2["parts"]:.2f} / {s2["fee"]:.2f} / {s2["smt"]:.2f} / {s2["tht"]:.2f} / {s2["pcb"]:.2f} |')
p(f'\nS2 @500: {res[500][2]["ext"]} unique extended parts, SMT joints {res[500][2]["js"]}, THT joints {res[500][2]["jt"]}.\n')
p('## 3. Levers (exact BOM delta) and mandatory ECO adds\n')
p('| ID | Lever | BOM delta | Δ$ @100 parts | Δ THT joints | Δ ext. feeders |'); p('|---|---|---|---|---|---|')
for i, n, d, dp, dj, de in LEVERS: p(f'| {i} | {n} | {d} | {dp:+.3f} | {dj:+d} | {de:+d} |')
for i, n, d, dp in MANDATORY: p(f'| {i} | **{n}** | {d} | {dp:+.3f} | 0 | {"+3 [EST]" if i == "M2" else 0} |')
p('\nNot used as levers (rejected or outside the constraints): removing/merging any SFL, keep-alive, inhibit, OVP/crowbar, supervisor or '
  'short-protection part; IPS4140HQ instead of TPS4H160B (rejected in RD-COST); TPS25926 as ECO-PWR-1 eFuse (rejected); ESP32-C3 instead of '
  'ESP32-S3 (GPIO budget + full firmware port, not evaluated); removing terminals (function). Basic-part substitutions for the 13 × BAT54WS / '
  '4 × SS110 extended diodes need the JLC parts DB (Mac) → [OPEN], not counted.\n')
p('## 4. Best case vs target (S2 + all levers L1–L5)\n')
p('| qty | S2 + L1–L5, **without** ECO-PWR-1 | S2 + L1–L5 + M1 + **M2 ECO-PWR-1** | target | gap without M2 | gap with M2 |'); p('|---|---|---|---|---|---|')
best = {}
for q in Q:
    dp = sum(l[3] for l in LEVERS); dj = sum(l[4] for l in LEVERS); de = sum(l[5] for l in LEVERS)
    a = build(single_keys, q, AREA_S2, 1, extra_parts=dp + MANDATORY[0][3], extra_tht_j=dj, ext_delta=de, stack=False)
    b = build(single_keys, q, AREA_S2, 1, extra_parts=dp + MANDATORY[0][3] + MANDATORY[1][3], extra_tht_j=dj, ext_delta=de + 3, stack=False)
    best[q] = (a, b)
    p(f'| {q} | {a["pcba"]:.2f} ({a["pcba"]*USD_THB:.0f} ฿) | {b["pcba"]:.2f} ({b["pcba"]*USD_THB:.0f} ฿) | {TARGET:.2f} | {a["pcba"]-TARGET:+.2f} | {b["pcba"]-TARGET:+.2f} |')
p('\n## 5. Where the Lite money is (S2 best case @500, parts only, top lines)\n')
agg = collections.defaultdict(lambda: [0, 0.0])
for k in single_keys:
    if k in RTC_REFS: continue
    r = LITE[k]; a = agg[r['MPN'][:34]]; a[0] += 1; a[1] += p100(r) * SC[500]
agg['USB4105-GF-A-060'][1] = USB_NEW * SC[500]; agg['TPS4H160BQPWPRQ1'][1] -= 0.65 * SC[500]
tot = sum(v[1] for v in agg.values())
p('| MPN | qty | $ @500 | share | function (must stay) |'); p('|---|---|---|---|---|')
FUN = {'ESP32-S3': 'MCU (kept)', 'TPS4H160': '4 × high-side output with current limit (short protection)', 'TPS7B86': '3V3 LDO (ECO-PWR-1 replaces it)',
       'TPS3700': 'OV/UV window supervisors (OVP latch, GND sense)', 'DMPH6050': 'rail switches A/B (independent inhibit)', 'KF2EDGRH': 'terminals',
       'TPS3808': 'rail/24 V supervisors', 'TCA9555': 'I/O expanders (readback)', 'SN74LVC1G74': 'SFL + seen latches', 'LMR51610': '5 V buck',
       'SN74LVC1G123': 'keep-alive monostables', 'SN74LVC1G11': 'safety AND gates'}
for m, (n, s) in sorted(agg.items(), key=lambda kv: -kv[1][1])[:14]:
    f = next((v for k, v in FUN.items() if k in m), '')
    p(f'| {m} | {n} | {s:.2f} | {100*s/tot:.0f} % | {f} |')
p(f'\nParts total in S2 best case @500 ≈ **${tot:.2f}** (without ECO-PWR-1). Safety logic + supervisors + output/rail switching alone are ≈ ${sum(v[1] for m, v in agg.items() if any(k in m for k in ("TPS4H160","TPS3700","DMPH6050","TPS3808","SN74LVC","TCA9555"))):.2f}.\n')
p('## 6. NRE and one-time cost [ESTIMATE, no quotes]\n')
NRE = [('Dedicated Lite PCB layout + review package (CNX engineering, ≈ 80–120 h)', 'in-house hours'),
       ('EVT-Lite build, 5 units (PCB + stencil + PCBA @5 + shipping)', f'≈ ${5 * best[5][0]["pcba"] + 60:.0f}'),
       ('Second engineering spin allowance (one re-spin)', f'≈ ${5 * best[5][0]["pcba"] + 60:.0f}'),
       ('Lite test fixture variant (bed-of-nails / pogo adapter)', '≈ $150'),
       ('Housing variant: closed J5/J6/AUX2 openings, smaller PCB bosses (Thai 3D print CAD)', 'in-house hours'),
       ('EMC / safety pre-compliance re-scan for a new PCB (Thai lab)', '[OPEN — quote needed]'),
       ('Firmware: Lite board-config + variant tests (Codex)', 'Codex hours'),
       ('S1 only: re-verification of SVC-100 Standard and SVC-200 on the new common PCB (full EVT again)', '≈ 2 × the S2 cash items + hours')]
p('| Item | Cost |'); p('|---|---|')
for a, b in NRE: p(f'| {a} | {b} |')
cash = 2 * (5 * best[5][0]['pcba'] + 60) + 150
p(f'\nCash NRE (S2, excluding hours and the EMC quote) ≈ **${cash:.0f}** → per unit ${cash/500:.2f} @500, ${cash/1000:.2f} @1000, ${cash/3000:.2f} @3000.\n')
p('## 7. Finished product (S2 best case, without / with ECO-PWR-1), per unit\n')
p('| qty | PCBA | plugs (J1/J2/J4) | enclosure | shipping | test | packaging | NRE share | **finished** | finished with ECO-PWR-1 |'); p('|---|---|---|---|---|---|---|---|---|---|')
for q in Q:
    a, b = best[q]; plugs = PLUG_PIN.get(q, PLUG_PIN[1000]) * 24; nre = cash / q if q >= 100 else 0
    f = a['pcba'] + plugs + ENC[q] + SHIP[q] / q + TEST[q] + PACK[q] + nre
    fb = f - a['pcba'] + b['pcba']
    p(f'| {q} | {a["pcba"]:.2f} | {plugs:.2f} | {ENC[q]:.2f} | {SHIP[q]/q:.2f} | {TEST[q]:.2f} | {PACK[q]:.2f} | {nre:.2f} | **{f:.2f}** ({f*USD_THB:.0f} ฿) | {fb:.2f} ({fb*USD_THB:.0f} ฿) |')
p('\n## 8. Conclusion (for review)\n')
a5, b5 = best[500]; a3, b3 = best[3000]
p(f'- The 500 THB PCBA target is **not reached** at 500 units in any scenario that keeps the safety architecture: best case S2 + all levers = '
  f'${a5["pcba"]:.2f} ({a5["pcba"]*USD_THB:.0f} ฿) without ECO-PWR-1, ${b5["pcba"]:.2f} ({b5["pcba"]*USD_THB:.0f} ฿) with it.')
p(f'- At 3000 units the best case is ${a3["pcba"]:.2f} ({a3["pcba"]*USD_THB:.0f} ฿) / ${b3["pcba"]:.2f} ({b3["pcba"]*USD_THB:.0f} ฿); the target would need the @3000 volume factor '
  '**and** no ECO-PWR-1 cost, or a cheaper verified ECO-PWR-1 equivalent (focused review item from RD-COST).')
p('- The biggest single saving is removing the B2B pair (2 × 72 hand-soldered joints + connectors + stack), worth more than all other levers together; it requires a single PCB '
  'and a CPU_PRESENT redesign (RL-R1).')
p('- Recommendation: keep Lite on the A15 two-board platform for Prototype-5 and the first market lots (no NRE, no delay). Start S2 (dedicated Lite PCB) only after '
  'ECO-PWR-1 is dispositioned and the Lite volume forecast is ≥ 1000/yr. S1 (common single PCB for all variants) is an R9 platform decision, not a Lite cost-down.')
p('- Open: RL-R1 CPU_PRESENT on a single PCB; JLC basic substitutes for extended diodes; pin-in-paste capability; PCB price model and @3000 factors (quotes need PO approval); EMC re-scan cost.')
open(os.path.join(H, 'R8_RD_LITE_500.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
