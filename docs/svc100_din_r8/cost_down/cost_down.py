"""RD-COST-01 / RD-COST-05: current SVC-100 / SVC-200 R8 BOM (baseline e21b475 + A14 fixes, R8_BOM_SVC-*.csv) split by functional
block and costed at 5 / 100 / 500 / 1000 units. Study only - nothing here is a quote, nothing changes the baseline.
Block = first rule (in order) whose net pattern matches any net of the part (KiCad netlists A14 pwr / A13 cpu).
Prices: Unit@100 from the BOM; other quantities scaled by the value-weighted ratio of the A8 4-price BOM (x1.337 @5, x0.855 @500,
x0.795 @1000) [ESTIMATE]. JLC fees from jlcpcb.com help pages (2026): Economic PCBA setup $8, extended-part feeder $3 per unique part
per order, SMT $0.0016-0.0017/joint, hand-solder $3.5/order + $0.0173/joint. Basic vs extended: price-class 'B' = basic, anything else
= extended [ASSUMED proxy - the JLC parts DB on the Mac was offline]."""
import csv, re, os, collections, xml.etree.ElementTree as ET
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, '..', '..', '..'))
NET = {'pwr': R + '/hardware/kicad/r8_claude/reports/a14/a14_svc_pwr_net.xml', 'cpu': R + '/hardware/kicad/r8_claude/reports/a13/a13_svc_cpu_net.xml'}
SC = {5: 1.337, 100: 1.0, 500: 0.855, 1000: 0.795}
BLOCKS = [  # (block, regex on net names)
    ('B2B / board-to-board', r'^(CPU_PRES\d_N)$'),
    ('Test points', r'^$'),
    ('24 V input + reverse polarity + surge', r'^(24V_IN|24V_F|REV_G|V24_SENSE)$'),
    ('5 V buck', r'^(24V_BUCK|BUCK_\w+|\+5V_BUCK)$'),
    ('3V3 LDO + clamp + OV latch/crowbar', r'^(CLAMP_\w+|OV_\w+|OVLATCH\w*|CROWBAR_G|OVEN_B|\+5V_LATCH|PG_3V3)$'),
    ('Safety logic (SFL, keep-alive, seen latches, supervisors)', r'^(SFL_\w+|KA_\w+|MS\d_\w+|SEEN_\w+|DROPN_\w+|RAIL_OK\w*|RAIL[AB]_\w+|LATCH_OK|TRIP_OK|FR_OK|PWR_OK|PG_24V|UV_SENSE|CPU_PRESENT|PRES_OK|GND_OK|GSENSE\w*|TPS3700_\w+|FLT_REL\w*|ARM_SEEN_\w+|EN_[AB])$'),
    ('Output drivers + rail switches', r'^(DRV_\w+|OUT\d|AND_OUT\d|OR\d+|IN_ANY|RAIL_[SGBD]\w*|24V_OUT_SW\w*|FOFF\d|OUT\d_CMD|OUT_FAULT_N|RAIL_RB\w*|DRV_IN_U\d)$'),
    ('RS-485 / RoomBus + field power', r'^(RB_\w+|FA_\w+|FB_\w+|24V_RB|24V_FIELD\w*|SHLD\d)$'),
    ('Digital / water / IR inputs', r'^(KEYCARD_\w+|DI\d_\w+|WATER\d\w*|IR_\w+|24V_IR|SVC_BTN)$'),
    ('I/O expanders + model ID', r'^(I2C_\w+|IOX_\w+|MODEL_ID\d|OUT\d_RB)$'),
    ('MCU, USB, RTC, buttons, LED', r'^(ESP_EN|BOOT_N|USB_\w+|RTC_\w+|U0\w+|STATUS_LED\w*|GPIO\d+_\w+|LED_\w+)$'),
    ('Decoupling / bulk (+3V3, 24 V rail)', r'^(\+3V3|24V_RAIL|GND)$'),
]
def nets_by_ref(board):
    d = collections.defaultdict(set)
    for n in ET.parse(NET[board]).getroot().iter('net'):
        for nd in n.iter('node'): d[nd.get('ref')].add(n.get('name').split('/')[-1])
    return d
NB = {b: nets_by_ref(b) for b in NET}
MPN_BLOCK = [('ESP32', 'MCU, USB, RTC, buttons, LED'), ('USB', 'Connectors (terminals, B2B, USB)'), ('TCA9555', 'I/O expanders + model ID'),
    ('TPS7B86', '3V3 LDO + clamp + OV latch/crowbar'), ('LT3086', '3V3 LDO + clamp + OV latch/crowbar'), ('THVD', 'RS-485 / RoomBus + field power'),
    ('TPS4H160', 'Output drivers + rail switches'), ('TPS26600', 'RS-485 / RoomBus + field power'), ('PCF85063', 'MCU, USB, RTC, buttons, LED'),
    ('LMR51610', '5 V buck'), ('TLV803', '3V3 LDO + clamp + OV latch/crowbar')]
def block(board, ref, value, mpn=''):
    for k, b in MPN_BLOCK:
        if k in mpn: return b
    if ref.startswith('TP'): return 'Test points'
    if ref.startswith('J'): return 'Connectors (terminals, B2B, USB)'
    nets = {n for n in NB[board].get(ref, ()) if not n.startswith('unconnected')}
    for name, rx in BLOCKS:
        if name in ('Test points',): continue
        if name.startswith('Decoupling'):
            if nets and nets <= {'+3V3', 'GND', '24V_RAIL', '+5V_LATCH'}: return name
            continue
        if any(re.match(rx, n) for n in nets): return name
    return 'Other'
def load(v):
    rows = [x for x in csv.DictReader(open(f'{R}/docs/svc100_din_r8/R8_BOM_SVC-{v}.csv')) if x['Fit'] == 'FIT']
    for x in rows: x['block'] = block(x['Board'], x['Ref'], x['Value'], x['MPN']); x['p'] = float(x['Unit@100'] or 0)
    return rows
def kind(x):
    r = x['Ref']
    if r.startswith(('R', 'C', 'L', 'F', 'D')) and not x['Footprint'].startswith('SOT'): return 'passive/discrete'
    if r.startswith(('U', 'Q', 'Y')): return 'IC/active'
    if r.startswith(('J', 'SW')): return 'connector/switch'
    return 'other'
THT = ('KF2EDGRH', 'PinSocket', 'PinHeader', 'CP_Radial', 'TerminalBlock')
JOINTS = {'R': 2, 'C': 2, 'D': 2, 'L': 2, 'F': 2, 'TP': 1}
def joints(x):
    fp = x['Footprint']; m = re.search(r'(\d+)x(\d+)', fp)
    for k, j in JOINTS.items():
        if x['Ref'].startswith(k) and not x['Ref'].startswith('Q'): return j
    n = re.search(r'-(\d+)(?:-1EP)?_', fp) or re.search(r'(\d+)P', fp)
    if 'SOT-23-6' in fp or 'SOT-363' in fp: return 6
    if 'SOT-23-5' in fp or 'SOT-353' in fp: return 5
    if 'SOT-23' in fp: return 3
    if 'ESP32' in fp: return 41
    if m and ('2x' in fp or 'x36' in fp): return int(m.group(1)) * int(m.group(2))
    return int(n.group(1)) if n else 8
PCB = {5: (9.0 + 5.0), 100: 3.20, 500: 1.92, 1000: 1.70}   # PCB A + B 4L ENIG [ESTIMATE, A8]
STACK = {5: 0.40, 100: 0.18, 500: 0.12, 1000: 0.10}
ENC = {5: 9.0, 100: 6.0, 500: 4.5, 1000: 3.8}             # Thai 3D print [ESTIMATE]
SHIP = {5: 60.0, 100: 120.0, 500: 300.0, 1000: 520.0}     # per order CN -> TH [ESTIMATE]
TEST = {5: 15.0, 100: 2.5, 500: 1.2, 1000: 0.9}           # functional test + fixture amortised, CNX in-house [ESTIMATE]
PLUGS = {100: {5: 1.64, 100: 1.24, 500: 1.11, 1000: 1.03}, 200: {5: 2.44, 100: 1.84, 500: 1.66, 1000: 1.53}}
out = []; p = out.append
p('# RD-COST-01 / 05 — current R8 BOM by functional block and cost by quantity (generated by cost_down/cost_down.py)\n')
p('Study only, not a quote. [ESTIMATE] lines have no supplier quote; RFQs need PO approval.\n')
summary = {}
for v in (100, 200):
    rows = load(v)
    p(f'## SVC-{v}: {len(rows)} placed parts\n')
    p('| Functional block | parts | ICs/active | passives/discretes | connectors/switches | unique LCSC | extended (unique) | parts $ @100 | share |')
    p('|---|---|---|---|---|---|---|---|---|')
    tot = sum(x['p'] for x in rows); byb = collections.defaultdict(list)
    for x in rows: byb[x['block']].append(x)
    for b, xs in sorted(byb.items(), key=lambda kv: -sum(x['p'] for x in kv[1])):
        k = collections.Counter(kind(x) for x in xs); s = sum(x['p'] for x in xs)
        p(f"| {b} | {len(xs)} | {k['IC/active']} | {k['passive/discrete']} | {k['connector/switch']} | {len({x['LCSC'] for x in xs})} | "
          f"{len({x['LCSC'] for x in xs if x['Src'] != 'B'})} | {s:.2f} | {100*s/tot:.0f} % |")
    ext = {x['LCSC'] for x in rows if x['Src'] != 'B'}
    smt = [x for x in rows if not any(t in x['Footprint'] for t in THT)]; tht = [x for x in rows if any(t in x['Footprint'] for t in THT)]
    js = sum(joints(x) for x in smt); jt = sum(joints(x) for x in tht)
    p(f'\nTotal parts $ @100 **{tot:.2f}**; unique LCSC {len({x["LCSC"] for x in rows})}; unique extended (proxy) **{len(ext)}**; SMT joints ≈ {js}, THT joints ≈ {jt}; '
      f'SMT parts {len(smt)}, THT parts {len(tht)}. Two boards, SMT both sides on PCB A (B.Cu passives) → Standard PCBA or two-side setup.\n')
    p('| qty | BOM parts | ext. feeder fee | SMT setup+joints | THT hand solder | PCB A+B + stack | **PCBA** | plugs | enclosure | shipping | test | **delivered controller** |')
    p('|---|---|---|---|---|---|---|---|---|---|---|---|')
    summary[v] = {}
    for q in (5, 100, 500, 1000):
        parts = tot * SC[q]; fee = 3.0 * len(ext) / q
        smt_c = (8.0 * 2 + 0.0017 * js * q) / q        # two boards, economic setup each [ESTIMATE: PCB A double-sided may need Standard $51]
        tht_c = (3.5 * 2 + 0.0173 * jt * q) / q
        pcb = PCB[q] + STACK[q]; pcba = parts + fee + smt_c + tht_c + pcb
        tot_d = pcba + PLUGS[v][q] + ENC[q] + SHIP[q] / q + TEST[q]
        summary[v][q] = (pcba, tot_d, parts, fee)
        p(f'| {q} | {parts:.2f} | {fee:.2f} | {smt_c:.2f} | {tht_c:.2f} | {pcb:.2f} | **{pcba:.2f}** | {PLUGS[v][q]:.2f} | {ENC[q]:.2f} | {SHIP[q]/q:.2f} | {TEST[q]:.2f} | **{tot_d:.2f}** |')
    tgt = (20, 25) if v == 100 else (25, 32)
    p(f'\nAt 500: PCBA **{summary[v][500][0]:.2f}** vs study target {tgt[0]}–{tgt[1]} → gap to the top of the band {summary[v][500][0]-tgt[1]:+.2f}, to the bottom {summary[v][500][0]-tgt[0]:+.2f}. '
      'Not yet included: ECO-PWR-1 delta and the V-7 network (see cost_down levers).\n')
    # top 15 lines
    agg = collections.defaultdict(lambda: [0, 0.0, '', ''])
    for x in rows:
        a = agg[x['MPN']]; a[0] += 1; a[1] += x['p']; a[2] = x['block']; a[3] = x['Src']
    p('Top cost lines @100:\n'); p('| MPN | qty | $ | block |'); p('|---|---|---|---|')
    for m, (n, s, b, sr) in sorted(agg.items(), key=lambda kv: -kv[1][1])[:15]: p(f'| {m} | {n} | {s:.2f} | {b} |')
    p('')
open(os.path.join(H, 'COST_BY_BLOCK.md'), 'w').write('\n'.join(out) + '\n')
import json; json.dump({str(k): {str(q): v for q, v in d.items()} for k, d in summary.items()}, open(os.path.join(H, 'cost_summary.json'), 'w'), indent=1)
print('\n'.join(out))
