"""R7I item 2: both ends of the HMI cable (main J6 <-> HMI J7), from the kicad-cli schematic netlists.
Checks that no relay-control net reaches the cable and lists every adjacent-conductor short."""
import sys,xml.etree.ElementTree as ET
def load(p):
    pins={};nets={}
    for n in ET.parse(p).getroot().iter('net'):
        nm=n.get('name').lstrip('/'); nodes=[(x.get('ref'),x.get('pin')) for x in n.iter('node')]; nets[nm]=nodes
        for k in nodes: pins[k]=nm
    return pins,nets
M,MN=load(sys.argv[1]); H,HN=load(sys.argv[2])
RELAY={'RLY1_CTRL','RLY2_CTRL','RLY3_CTRL','RLY4_CTRL','GATE1','GATE2','GATE3','GATE4','RLY_ARM','ARM_Q','ARM_B','ARM_CX','ARM_RC','RLY_INH','RLY_INH_A','RLY_5V','COIL1','COIL2','COIL3','COIL4','EN'}
bad=0
print('pin | main J6 net | HMI J7 net | HMI loads on that net')
for i in range(1,11):
    mn=M.get(('J6',str(i)),'?'); hn=H.get(('J7',str(i)),'?')
    loads=[f'{r}.{p}' for r,p in HN.get(hn,[]) if r!='J7'] if not hn.startswith('unconnected') else []
    flag=' <-- RELAY NET' if mn in RELAY else ''
    if mn in RELAY: bad+=1
    print(f'{i:>2} | {mn} | {hn} | {",".join(loads) or "-"}{flag}')
# main-side: which components are on each J6 net
print('\nmain-board parts on each J6 net:')
for i in range(1,11):
    mn=M.get(('J6',str(i)))
    if mn and not mn.startswith('unconnected'): print(f' J6.{i} {mn}: {",".join(r+"."+p for r,p in MN[mn] if r!="J6")}')
print('\nadjacent-conductor shorts (1x10 PH ribbon, neighbours i/i+1):')
for i in range(1,10):
    a=M.get(('J6',str(i))); b=M.get(('J6',str(i+1)))
    print(f' {i}-{i+1}: {a} <-> {b}')
print('\nRESULT','PASS (no relay-control net on the cable)' if bad==0 else f'FAIL ({bad} relay nets on the cable)')
