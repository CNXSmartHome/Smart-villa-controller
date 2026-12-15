#!/usr/bin/env python3
"""EVT-R6 RD-55: tolerance stacks for the B2 nose LAN integration (worst case and RSS).
Datum: the cover. Contributors are +/- symmetric; D = datasheet/drawing, A = assumed (to be replaced by supplier data / sample measurement).
Nominal gaps are taken from the CAD run (interference_r6.json / run_r6.log)."""
import math,json,sys
C={ # name: (tol, class)
 'cover wall / boss position (moulding)':(0.10,'A'),'cover opening position':(0.10,'A'),
 'bracket arm length':(0.10,'A'),'bracket-adapter fit (M2 screw clearance)':(0.10,'A'),
 'adapter PCB thickness 1.6':(0.16,'D JLC +/-10 %'),'adapter PCB outline (CNC)':(0.20,'D JLC'),
 'socket body height 8.5':(0.20,'A'),'pin seating float':(0.20,'A'),
 'WIZ850io header spacer 2.54':(0.10,'D/R'),'WIZ850io PCB thickness 1.6':(0.16,'D/R'),'WIZ850io RJ45 height 13.61':(0.25,'D/R'),
 'WIZ850io PCB outline':(0.20,'A'),'HMI PCB outline (CNC)':(0.20,'D JLC'),'HMI hole to edge':(0.10,'A'),'HMI hole/boss fit':(0.15,'A'),
 'main PCB hole position':(0.10,'A'),'main PCB to base boss fit':(0.15,'A'),'IDC header body (Wurth)':(0.15,'D'),
}
X_CHAIN=['cover wall / boss position (moulding)','bracket arm length','bracket-adapter fit (M2 screw clearance)','adapter PCB thickness 1.6','socket body height 8.5','pin seating float','WIZ850io header spacer 2.54','WIZ850io PCB thickness 1.6']
STACKS=[
 ('G1 RJ45 body to cover side wall (x)',1.00,X_CHAIN+['WIZ850io RJ45 height 13.61']),
 ('G2 module PCB to HMI right edge (x)',1.20,X_CHAIN+['HMI PCB outline (CNC)','HMI hole to edge','HMI hole/boss fit','cover wall / boss position (moulding)']),
 ('G3 RJ45 plug/body to front opening edge (x/y)',0.60,X_CHAIN+['WIZ850io RJ45 height 13.61','cover opening position']),
 ('G4 adapter top edge to HMI underside (z)',1.20,['cover wall / boss position (moulding)','bracket arm length','adapter PCB outline (CNC)','HMI hole/boss fit']),
 ('G5 keying bar to module end, correct orientation (z)',1.40,['cover wall / boss position (moulding)','bracket arm length','pin seating float','WIZ850io PCB outline']),
 ('G6 keying bar overlap with reversed module PCB (z)',3.20,['cover wall / boss position (moulding)','bracket arm length','pin seating float','WIZ850io PCB outline']),
 ('G7 new H3 screw/post to J9 IDC header',3.62,['main PCB hole position','IDC header body (Wurth)','main PCB to base boss fit']),
]
out=[]; p=lambda s:(out.append(s),print(s))
p('%-58s %6s %6s %6s %8s %8s %s'%('gap','nom','WC','RSS','min WC','min RSS','verdict'))
for n,nom,ch in STACKS:
    wc=sum(C[k][0] for k in ch); rss=math.sqrt(sum(C[k][0]**2 for k in ch))
    v='PASS (WC)' if nom-wc>0 else ('PASS (RSS only) - WC fails' if nom-rss>0 else 'FAIL')
    p('%-58s %6.2f %6.2f %6.2f %8.2f %8.2f %s'%(n,nom,wc,rss,nom-wc,nom-rss,v))
p('\ncontributors:'); [p('  %-44s +/-%.2f  %s'%(k,v[0],v[1])) for k,v in C.items()]
open(sys.argv[1] if len(sys.argv)>1 else 'TOLERANCE-STACK-R6.txt','w').write('\n'.join(out)+'\n')
