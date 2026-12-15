#!/usr/bin/env python3
"""Independent check of the KiCad-exported netlist: GPIO map and mains/SELV separation."""
import sys, xml.etree.ElementTree as ET
nets={n.get('name'):{(x.get('ref'),x.get('pin')) for x in n.iter('node')} for n in ET.parse('svc100_din_r1.net').iter('net')}
at={p:n for n,s in nets.items() for p in s}
exp={'37':'RLY1_CTRL','31':'RLY2_CTRL','30':'RLY3_CTRL','26':'RLY4_CTRL','13':'DI1','12':'DI2','11':'DI3','10':'DI4','28':'RS485_TX','27':'RS485_RX','33':'SDA','36':'SCL','16':'BTN_SET','6':'PULSE','24':'LED_STAT','25':'IO0'}
err=[(p,at.get(('U2',p)),e) for p,e in exp.items() if at.get(('U2',p))!=e]
main={'AC_L','AC_N','AC_LF','COM','COM_F','OUT1','OUT2','OUT3','OUT4'}; assert main<=set(nets)
parts={r for n in main for r,_ in nets[n]}
br=sorted({r for (r,p),n in at.items() if r in parts and n not in main and not n.startswith('unconnected')})
ok=not err and br==['K1','K2','K3','K4','PS1'] and at[('U4','1')]=='RS485_RX' and at[('U4','4')]=='RS485_TX'
print('nets',len(nets),'gpio errors',err,'\nmains parts',sorted(parts),'\nacross barrier',br,'\nRESULT','PASS' if ok else 'FAIL'); sys.exit(not ok)
