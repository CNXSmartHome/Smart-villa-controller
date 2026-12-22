"""V-7 investigation rev 2 (reviewer disposition on d72a7be): fault matrix for one A8 RS-485 port (RB, FA, FB identical).
Topology (A8 netlists): terminal -> series element S (per leg) -> SMAJ30CA (bidirectional, to GND) -> THVD2410 bus pins;
PCB B DIP4 per bus: pos1 TERM120 (A-120R-B), pos2 TERM600 (A-604R-B), pos3 BIAS_A (+3V3-560R-A), pos4 BIAS_B (B-560R-GND).
All 16 DIP states x miswire sources x series options. Steady state only + a TVS/PTC coordination estimate.
Ratings used (listing values, read 2026-12-22): 0805 thick film 0.125 W / 150 V (C17673 class); DIP DSIC04TSGET 24 V/25 mA,
DSIC-4P-TP 50 V/100 mA; SMAJ30CA VRWM 30 V, VBR 33.3-36.8 V, VC 48.4 V @ 8.3 A, 400 W 10/1000 us (C110043 listing);
THVD2410 bus abs max +-70 V (TI SLLSF20B); PTC option B: SMD1206P005TF / FSMD005-1206 class 60 V, Ihold 50 mA, Itrip 150 mA,
R 1.6..15 ohm, R1max up to 50 ohm (JLC listings C20797 / C181348); PTC 100 mA class [VERIFY part];
TBU option A: TBU-CA065-200: Itrigger 200/300/400 mA min/typ/max, Vreset 12..20 V, Rdevice ~5..12 ohm [VERIFY exact].
Nothing here is a PASS: arithmetic on rated values, no bench data."""
import itertools
V33 = 3.3
SRC = [('24 V A-GND', 'A', 28.8), ('24 V B-GND', 'B', 28.8), ('24 V A-B', 'AB', 28.8), ('48 V PoE A-GND', 'A', 57.0),
       ('48 V PoE A-B', 'AB', 57.0), ('reverse 24 V A=-24', 'A', -28.8), ('reverse 24 V B=-24', 'B', -28.8)]
P0805, V0805 = 0.125, 150
TVS_VBR_MIN = 33.3
DIPS = {'DSIC04TSGET (24 V/25 mA)': (24, 0.025), 'DSIC-4P-TP (50 V/100 mA)': (50, 0.100)}
SERIES = {'none (A8 RB)': None, 'PTC 50 mA hold (B)': (0.050, 0.150), 'PTC 100 mA hold (B, [VERIFY])': (0.100, 0.300), 'TBU 200 mA (A)': (0.200, 0.400)}


def network(state, mode, v):
    """Return {resistor: current} for one DIP state; the other bus line floats (only high-Z transceiver + bias)."""
    t120, t600, ba, bb = state
    I = {}
    if mode == 'AB':
        if t120: I['120R'] = v / 120
        if t600: I['604R'] = v / 604
        if ba: I['560R bias A'] = (v - V33) / 560 if v > V33 else 0   # A driven high, B at 0 via bias B
        if bb: I['560R bias B'] = 0.0
    elif mode == 'A':
        if ba: I['560R bias A'] = (v - V33) / 560
        # A forced, B pulled by bias B to GND (if on) through the termination -> termination current
        rb = 560 if bb else None
        rt = [r for r, on in ((120, t120), (604, t600)) if on]
        if rt and rb:
            rpar = 1 / sum(1 / r for r in rt); i = v / (rpar + rb)
            for r in rt: I[f'{r if r == 120 else 604}R'] = i * rpar / r
            I['560R bias B'] = i
    elif mode == 'B':
        if bb: I['560R bias B'] = v / 560
        ra = 560 if ba else None
        rt = [r for r, on in ((120, t120), (604, t600)) if on]
        if rt and ra:
            rpar = 1 / sum(1 / r for r in rt); i = (v - V33) / (rpar + ra)
            for r in rt: I[f'{r if r == 120 else 604}R'] = i * rpar / r
            I['560R bias A'] = i
    return I


R_OF = {'120R': 120, '604R': 604, '560R bias A': 560, '560R bias B': 560}
print('# V-7 fault matrix (steady state, one port)\n')
worst = {}
rows = []
for (name, mode, v), state in itertools.product(SRC, itertools.product((0, 1), repeat=4)):
    I = network(state, mode, abs(v))
    tot = sum(I.values())
    pmax = max([abs(i) ** 2 * R_OF[k] for k, i in I.items()] or [0])
    tvs = abs(v) > TVS_VBR_MIN
    for sname, s in SERIES.items():
        if s is None: verdict = 'no limit'
        else:
            hold, trip = s
            if tvs: verdict = 'TVS conducts -> S must trip (see coordination)'
            elif tot >= trip: verdict = 'trips (>= Itrip max)'
            elif tot <= hold: verdict = 'SUB-TRIP: never trips'
            else: verdict = 'UNCERTAIN (hold..trip window)'
        key = (name, sname)
        r_over = pmax > P0805 and (verdict.startswith('SUB') or verdict.startswith('UNC') or verdict == 'no limit')
        worst.setdefault(key, [0, 0, 0]); worst[key][0] += 1; worst[key][1] += r_over
        if state == (1, 1, 1, 1) or (state == (0, 0, 0, 0)):
            rows.append((name, ''.join(map(str, state)), sname, tot, pmax, verdict))
print('| source | DIP 120/600/BA/BB | series | DC current | worst resistor P | series element behaviour |')
print('|---|---|---|---|---|---|')
for r in rows: print(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]*1000:.0f} mA | {r[4]:.2f} W | {r[5]} |')
print('\n## Count of DIP states (of 16) where a 0805 resistor exceeds 0.125 W and the series element does NOT trip')
print('| source | ' + ' | '.join(SERIES) + ' |'); print('|---|' + '---|' * len(SERIES))
for name, mode, v in SRC:
    print(f'| {name} | ' + ' | '.join(f'{worst[(name, s)][1]}/16' for s in SERIES) + ' |')

print('\n## DIP contact stress (switch closed, worst state per source)')
for dn, (dv, di) in DIPS.items():
    bad = []
    for name, mode, v in SRC:
        imax = max(max(network(st, mode, abs(v)).values() or [0]) for st in itertools.product((0, 1), repeat=4))
        if abs(v) > dv or imax > di: bad.append(f'{name}: {abs(v):g} V / {imax*1000:.0f} mA')
    print(f'- {dn}: ' + ('exceeded for ' + '; '.join(bad) if bad else 'inside rating'))

print('\n## TVS / series coordination at 48 V PoE (57 V), A-GND, all DIP OFF')
for sname, r_ser, t_ms in (('PTC 50 mA, R 3.6 ohm, trip ~[VERIFY] 10 ms at this current', 3.6, 10), ('PTC 100 mA, R ~1.5 ohm [VERIFY], ~20 ms', 1.5, 20),
                           ('TBU 200 mA, blocks in ~1 us', 8.0, 0.001)):
    vt = 36.8; i = (57 - vt) / r_ser; e = vt * i * t_ms / 1000
    print(f'- {sname}: TVS current ~{i:.1f} A (limited by source too), TVS energy ~{e:.3f} J vs SMAJ30CA 400 W x 1 ms = 0.4 J -> '
          + ('**exceeds**' if e > 0.4 else 'inside') + ' (source impedance ignored = worst case)')

print('\n## Signal integrity with series elements (driver Vod min 1.5 V into 54 ohm, two nodes each with 2 legs)')
for nm, r in (('PTC 50 mA cold 1.6-3.6 ohm', 3.6), ('PTC 50 mA R1max after trip 15-50 ohm', 50), ('PTC 100 mA ~1.5 ohm [VERIFY]', 1.5), ('TBU 200 mA ~5-12 ohm', 12)):
    vrx = 1.5 * 54 / (54 + 4 * r)
    print(f'- {nm}: received |Vod| ~{vrx:.2f} V (THVD2410 threshold +-0.2 V) -> ' + ('margin OK' if vrx > 0.6 else '**marginal**'))
print('- Legitimate bus current: driver into 54 ohm ~ 1.5-3.3 V / 54 ohm = 28-61 mA per transmitting node -> a 50 mA-hold PTC can heat/trip on long frames: **conflict**.')
print('\n## Recovery')
print('- PTC: resets after fault removal + cooling (seconds); resistance stays near R1max (up to 50 ohm) for up to ~1 h -> degraded SI after a trip.')
print('- TBU: stays blocked while line voltage > Vreset (12..20 V); auto-resets when the fault is removed; no resistance drift.')
