"""RD-A14-01: compare the pin number -> name of every symbol used in the given schematics against
gen/symbol_pin_reference.csv (manufacturer pin tables). Symbols with empty pin names (KiCad 74xGxx gates)
are checked by function: the reference GND/VCC pins must sit on a ground / supply net in the KiCad netlist,
and an output pin (Y/Q) must not share a net with a supply.
Usage: a14_symbol_audit.py <report.md> <sch>[=<kicad netlist.xml>] ...  (netlist optional; without it only the name check runs)"""
import sys, csv, re, json, os, collections
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a14_symbol_pins import symbols
rep = sys.argv[1]; pairs = [a.split('=') + [None] for a in sys.argv[2:]]; schs = [p[0] for p in pairs]
ref = collections.defaultdict(dict); src = {}
for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'symbol_pin_reference.csv'))):
    ref[r['symbol']][r['pin']] = r['function']; src[r['symbol']] = r['source']
norm = lambda s: re.sub(r'[~{}\s]', '', s).upper().replace('RCEXT', 'RCEXT')
syms = {}; uses = collections.defaultdict(set); pinnet = {}
for f, nf, *_ in pairs:
    s, u = symbols(f); b = os.path.basename(f)
    for kk, v in s.items(): syms.setdefault(kk, v)
    for kk, v in u.items(): uses[kk] |= {(b, x[0]) for x in v}
    if nf:
        r = ET.parse(nf).getroot()
        for n in r.iter('net'):
            for nd in n.iter('node'): pinnet[(b, nd.get('ref'), nd.get('pin'))] = n.get('name').split('/')[-1]
SUP = re.compile(r'^(\+3V3|\+5V\w*|24V\w*|GND)$')
out = ['# A14-01 symbol pin audit vs manufacturer pin tables', '', f'Schematics: {", ".join(os.path.basename(x) for x in schs)}', '',
       '| Symbol | Uses | Result | Mismatches | Source |', '|---|---|---|---|---|']
fails = 0; unref = []
for kk, pins in sorted(syms.items()):
    lib = kk.split(':')[0]
    if lib in ('Device', 'power', 'Connector_Generic') or 'TestPoint' in kk: continue
    if kk not in ref: unref.append(kk); continue
    mm = []
    have = {n: nm for n, nm, et in pins}
    for n, fn in ref[kk].items():
        if n not in have: mm.append(f'pin {n} missing'); continue
        if have[n] and norm(have[n]) != norm(fn) and not (fn == 'EP' and norm(have[n]) in ('EP', 'GND', 'RTN')):
            mm.append(f'pin {n}: symbol {have[n]} / datasheet {fn}')
    for n in have:
        if n not in ref[kk]: mm.append(f'pin {n} not in datasheet')
    # functional check of supply pins on the netlists (catches gate symbols with blank names)
    for (nf, rr, pn), net in pinnet.items():
        if (nf, rr) in uses[kk] and pn in ref[kk]:
            fn = ref[kk][pn].upper()
            if fn in ('GND', 'VSS') and net != 'GND': mm.append(f'{rr}.{pn} ({fn}) on {net}')
            if fn in ('VCC', 'VDD') and not SUP.match(net) and not net.startswith('RTC_VDD'): mm.append(f'{rr}.{pn} ({fn}) on {net}')
            if fn in ('Y', '1Y', '2Y', '3Y', '4Y', 'Q') and SUP.match(net): mm.append(f'{rr}.{pn} ({fn}) output tied to {net}')
    res = 'PASS' if not mm else 'FAIL'; fails += bool(mm)
    out.append(f'| {kk} | {len(uses[kk])} | {res} | {"; ".join(mm) or "-"} | {src[kk]} |')
out += ['', f'Symbols failing: {fails}', '', 'Not in the reference table (KiCad official library symbol paired with its own library footprint, or candidate-only part to be checked when incorporated):', '']
out += [f'- {x} (uses: {len(uses[x])})' for x in unref]
open(rep, 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[-(len(unref) + 4):])); print('fails', fails)
