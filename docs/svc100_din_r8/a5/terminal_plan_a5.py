"""A5 terminal plan T6: Phoenix BC 107,6 with U22 upper part (22.35 mm connection depth; Phoenix data sheet 102981: U22 allows
'double-level connection terminal blocks'), Phoenix PTDA push-in double-connection plugs on PST pin strips.
Vendor data used (phoenixcontact.com product pages, 2026-12-21):
  PTDA 2,5/..-PH-5,0 : 13.5 A, 400 V (III/2), 2.5 mm2, pitch 5.0, 2 connections per position (6 pos -> 12 connections)
  PTDA 1,5/..-PH-3,5 : 8 A, 240 V (III/2), 1.5 mm2, pitch 3.5, 2 connections per position (8 pos -> 16 connections)
  BC 107,6 single level (U11 data sheet): max 40 positions at 5 mm or 48 at 3.5 mm, both sides together.
Capacity check uses the vendor position counts (fractional use), not envelope boxes. Wire access and exact edge positions need vendor CAD."""
BLOCKS = [  # name, positions, pitch, variant, note
    ('J_PWR 24V in / loop-through (2 pos x 2 conn)', 2, 5.0, '', '13.5 A >= F1 4.5 A; replaces 4-pos MSTBA (loop-through now by 2nd connection)'),
    ('J_OUT1-4 + 0V x2', 6, 5.0, '', 'unchanged positions'),
    ('J_OUT56 + 0V', 3, 5.0, '200', 'was 4 x 3.81 (OUT5, OUT6, 0V, 0V) -> 3 x 5.0, 0V has 2 connections'),
    ('J_DI keycard + DI1-4 + 0V', 6, 5.0, '', 'unchanged'),
    ('J_AUX2 24V_FIELD, 0V', 2, 5.0, '', ''),
    ('J_AUX3 24V_FIELD, 0V', 2, 5.0, '200', ''),
    ('J_RB +24V, 0V, A, B (in + out on 2nd connection)', 4, 3.5, '', 'replaces J_RB1 + J_RB2 (8 pos); 1.2 A << 8 A'),
    ('J_BUS2 A, B, COM, SHLD (daisy on 2nd connection)', 4, 3.5, '', 'replaces J_BUS2A + J_BUS2B'),
    ('J_BUS3 A, B, COM, SHLD (daisy)', 4, 3.5, '200', 'replaces J_BUS3A + J_BUS3B'),
    ('J_PULSE W1, W2, 0V', 3, 3.5, '', ''),
    ('J_IR 24V, LED_K, RX, 0V', 4, 3.5, '200', ''),
]
for var in ('100', '200'):
    sel = [b for b in BLOCKS if var == '200' or b[3] != '200']
    p5 = sum(b[1] for b in sel if b[2] == 5.0); p35 = sum(b[1] for b in sel if b[2] == 3.5)
    frac = p5 / 40 + p35 / 48
    length = sum(b[1] * b[2] for b in sel)
    print(f'SVC-{var}: {p5} pos @5.0 + {p35} pos @3.5 = {p5+p35} positions ({2*(p5+p35)} connections); '
          f'pitch length {length:.1f} mm; vendor capacity use {100*frac:.0f} %  -> {"within published capacity" if frac <= 1 else "EXCEEDS"}')
print('\nA4 SVC-200 needed 55 positions (single connection) and did not fit; T6 needs 40 positions with 80 connections.')
print('Functions, current/voltage ratings and conductor size are kept or raised (13.5 A/400 V/2.5 mm2 and 8 A/240 V/1.5 mm2 vs')
print('A4 MSTBA/MKDS 5.08 and MC 3.81). Daisy-chain is by the second push-in connection of the same position (no twin-ferrule).')
print('NOT proven: block end allowances, housing locked zones, PCB edge offsets, 45-degree wire entry vs front cover, label space,')
print('tool access for push-in release, PST pin-strip footprints -> vendor STEP + drawing 102981 Fig. 21/22 needed (open MECH-1).')
