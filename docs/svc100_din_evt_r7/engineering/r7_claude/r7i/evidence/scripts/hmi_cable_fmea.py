"""R7I item 3: HMI cable fault table (main J6 <-> HMI J7, 1x10 PH 2.0 mm, after R7I).
Fault classes: every single conductor open (10), every pin-pin short incl. non-adjacent (45), every pin to +3V3 / GND (20),
and an end-reversed cable (pin i <-> pin 11-i). Effects are derived from the R7I netlists (see hmi_cable_check.py) and the
interface spec. Main-side driver strength: ESP32 push-pull ~30 ohm (worst case for overcurrent)."""
import csv,sys,itertools
NET={1:'+3V3',2:'SDA',3:'SCL',4:'BTN_SET',5:'LED_STAT',6:'GND',7:'NC',8:'NC',9:'NC',10:'NC'}
KIND={'+3V3':'rail','GND':'gnd','SDA':'od','SCL':'od','BTN_SET':'in_pu','LED_STAT':'pp_out','NC':'nc'}
def short(a,b):
    ka,kb=KIND[NET[a]],KIND[NET[b]]; ks={ka,kb}; na,nb=NET[a],NET[b]
    if 'nc' in ks:
        o=na if kb=='nc' else nb
        return ('none','NC conductor tied to %s: HMI side H_Rx goes only to DNP pads (floating copper). No effect'%o,'-')
    if ks=={'rail','gnd'}: return ('none (safe)','+3V3 shorted: rail collapses, U7 drops EN, U2 reset, gates pulled low, keep-alive stops -> relays off. Buck in current limit until fault removed; available power limited (IRM-10 LPS)','assessor: cable/connector rating under rail short (PS1/LPS)')
    if ks=={'rail','pp_out'} or ks=={'gnd','pp_out'}: return ('none','LED_STAT (GPIO2) fights the rail when driven to the opposite level: ~110 mA into the pin (over abs. max). Risk of GPIO2/U2 damage; if U2 fails, keep-alive stops -> relays off. NET LED wrong. At reset: strap affected only together with IO0 low','robustness: Future (series R on LED_STAT) unless assessor requires')
    if 'pp_out' in ks and ('od' in ks or 'in_pu' in ks):
        o=nb if ka=='pp_out' else na
        return ('none','LED_STAT drives %s: I2C errors or false SET press (SET = beep / long press -> provisioning, no relay command). GPIO current limited by 4.7k/10k pull-up'%o,'Codex: provisioning timeout (FW-05)')
    if ks<= {'rail','od','in_pu'} :
        return ('none','pull-up line tied high: I2C stuck/idle or SET reads released. No effect on relays','-')
    if 'gnd' in ks:
        o=nb if ka=='gnd' else na
        return ('none','%s held low: I2C bus stuck (RTC DNP, OLED DNP) or SET reads pressed -> long press enters provisioning. No relay command'%o,'Codex: provisioning timeout (FW-05)')
    if ks=={'od'} or ks=={'od','in_pu'}:
        return ('none','I2C lines/SET shorted together: I2C errors, possible false SET press. No relay command','-')
    return ('review','unclassified','-')
rows=[]
for p in range(1,11):
    n=NET[p]
    eff={'+3V3':'PWR LED off (NET LED is driven by GPIO2 and still works); SET pull-up is on the main board so SET still works',
         'GND':'HMI loses ground: LEDs off, SET inoperative (reads released)','SDA':'no effect (OLED DNP, RTC DNP)','SCL':'no effect',
         'BTN_SET':'SET inoperative (reads released, main-board pull-up)','LED_STAT':'NET LED off','NC':'no effect'}[n]
    rows.append(['open','J6.%d (%s)'%(p,n),'none',eff,'-'])
for a,b in itertools.combinations(range(1,11),2):
    r=short(a,b); rows.append(['short','J6.%d-%d (%s-%s)%s'%(a,b,NET[a],NET[b],' adjacent' if b==a+1 else ''),r[0],r[1],r[2]])
for p in range(1,11):
    for rail,k in (('+3V3',1),('GND',6)):
        if p==k: continue
        r=short(p,k); rows.append(['to '+rail,'J6.%d (%s) -> %s'%(p,NET[p],rail),r[0],r[1],r[2]])
rows.append(['reversed cable','J6.i -> J7.(11-i)','none','J6.1 +3V3 -> J7.10 (H_R4, DNP pads); J6.6 GND -> J7.5 H_STAT; J6.5 LED_STAT -> J7.6 H_GND; J6.7-10 (NC) -> J7.1-4. HMI unpowered, LED_STAT drives the HMI ground through the LEDs (few mA). PH housing is keyed; only a wrongly crimped cable can do this','incoming check of cable pinout'])
w=csv.writer(open(sys.argv[1],'w',newline='')); w.writerow(['fault','where','relay effect','effect','action']); w.writerows(rows)
from collections import Counter
print('faults',len(rows),'relay effects:',dict(Counter(r[2] for r in rows)))
print('actions:',dict(Counter(r[4] for r in rows)))
