"""blocks.py : SVC-100 functional block assignment (from schematic sheets + circuit role) and fixed/movable policy."""
BLOCKS = {
 'BUCK':   'U1 L1 C3 C4 C5 C6 C7 R1 R2 D1 D3 C1 C2 C8 D36 D39'.split(),
 'PSUMON': 'U9 Q9 R5 R12 R13 C11 C15'.split(),
 'RELAYDRV':'Q1 Q2 Q3 Q4 R10 R11 R20 R21 R30 R31 R40 R41 D11 D12 D13 D14'.split(),
 'INHIBIT': 'Q7 Q8 Q10 U16 U7 R6 R7 R8 R9 R16 C12 C13 C17'.split(),
 'MCU':    'U2 C20 C21 C22 C23 C25 R50 R51 R52 R53 R54 SW1 BT1 U5'.split(),
 'USBUART':'U3 D20 J5 R55 R56 R57 R58 R59 R60 Q5 Q6 C24 U8 C9 C10 C16 R15 R3 R4'.split(),
 'RS485':  'U4 D21 F3 F4 JP1 R61 R62 R63 R64 J2'.split(),
 'DI':     'U11 U12 U13 U14 U15 R70 R71 R72 R73 R80 R81 R82 R83 R90 R91 R92 R93 R100 R101 R102 R103 R110 R111 R112 R113 R114 D31 D32 D33 D34 D35 D51 D52 D53 D54 D55 D61 D62 D63 D64 D65 C30 C31 C32 C33 C34 C35 F5 J3'.split(),
 'LAN':    'U17 U18 R121 R122 R123 R124 R125 R126 R127 R132 C60 C61 C62 C63 J9'.split(),
}
MAINS_FP = 'K1 K2 K3 K4 F1 F2 PS1 RV1 J1'.split()
# fixed: MAINS parts, all connectors/mechanical interfaces, mounting holes, ESP32 module (U.FL + HMI/LAN clearance chain),
# coin cell, button, and the accepted buck power stage (RD-107: preserve C4 bootstrap geometry)
FIXED = set(MAINS_FP + 'J2 J3 J5 J6 J9 H1 H2 H3 U2 BT1 SW1 U1 L1 C3 C4 C5 C6'.split())
def block_of(ref):
    for k, v in BLOCKS.items():
        if ref in v: return k
    if ref.startswith('TP'): return 'TP'
    if ref.startswith('H') or ref in MAINS_FP or ref == 'J6': return 'FIXED'
    return 'MISC'
