"""V-7 / ECO-9R focused review input (RD-A8-BOM-REVIEW): sustained DC miswire on an A8 RS-485 port.
Topology from the committed A8 netlists (per bus RB / FA / FB on PCB B, protection on PCB A):
  terminal -> series element F3/F4 'TBD (V-7)' -> SMAJ30CA to GND -> B2B -> PCB B:
  DIP pos1 TERM120: A - 120R - B ; pos2 TERM600: A - 604R - B ; pos3 BIAS_A: +3V3 - 560R - A ; pos4 BIAS_B: B - 560R - GND
Miswire sources: 24 V SELV supply (28.8 V max = 24 V +20 %) and 48 V passive PoE (57 V max).
Parts: 0805 thick film 0.125 W (C17673 class), SMAJ30CA VBR 33.3 V min, DIP switch 24 V / 25 mA (DSIC04TSGET class).
Every result is arithmetic on rated values: no bench data, nothing here is a PASS."""
V3 = 3.3
CASES = [('24 V supply', 28.8), ('48 V passive PoE', 57.0)]
P_0805 = 0.125
SMAJ30_VBR_MIN = 33.3
DIP_V, DIP_I = 24.0, 0.025

print('# RS-485 sustained miswire screening (A8 topology, series element = short, i.e. TBD)\n')
print('| miswire | path | DIP pos | current | resistor power | 0805 0.125 W | DIP 24 V/25 mA | SMAJ30CA |')
print('|---|---|---|---|---|---|---|---|')
for name, v in CASES:
    tvs = 'conducts (V > VBR min) -> current set only by the series element' if v > SMAJ30_VBR_MIN else 'below VBR: leakage only'
    rows = [('A to GND, bias A ON (560R to +3V3)', 'BIAS_A', (v - V3) / 560, (v - V3) ** 2 / 560),
            ('B to GND, bias B ON (560R to GND)', 'BIAS_B', v / 560, v ** 2 / 560),
            ('A-B differential, TERM120 ON', 'TERM120', v / 120, v ** 2 / 120),
            ('A-B differential, TERM600 ON', 'TERM600', v / 604, v ** 2 / 604),
            ('A or B to GND, all DIP OFF', '-', 0.0, 0.0)]
    for path, dip, i, p in rows:
        r_ok = 'ok' if p <= P_0805 else f'**{p / P_0805:.0f}x over**'
        d_ok = '-' if dip == '-' else ('ok' if (v <= DIP_V and i <= DIP_I) else '**over rating**')
        print(f'| {name} {v:g} V | {path} | {dip} | {i*1000:.0f} mA | {p:.2f} W | {r_ok} | {d_ok} | {tvs} |')
print(f'\nBias A ON also injects {(28.8 - V3)/560*1000:.0f} mA (24 V case) into +3V3 through 560R: the LDO cannot sink it ->')
print('+3V3 rises -> TPS3700 OV latch + crowbar (A8 OVP) trips. Safe-state result, but the whole controller drops on a bus miswire.')
print('\nConclusions (screening):')
print('1. With the series element shorted (TBD), every DIP-ON state fails the 0805 resistor and the DIP contact rating at 24 V already.')
print('2. With all DIP OFF, 24 V is inside THVD2410 +-70 V abs max and below SMAJ30CA VBR; 48 V exceeds VBR -> the TVS conducts and')
print('   only a series element can limit it. A series element is therefore required for the 48 V case regardless of DIP state.')
print('3. The DIP switch rating (24 V / 25 mA) is below the 48 V miswire even when the resistors survive -> 50 V-rated switch needed (alt).')
