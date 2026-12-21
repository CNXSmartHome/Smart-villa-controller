"""A2 worst-case calculations (inputs cite datasheets in R8_SCH_A2_VERIFICATION.md)."""
import itertools
print('--- UV detector TPS3808G01 + 499k/10k/1M hysteresis (PG_24V pull-up 10k to 3V3)')
res=[]
for vit,rt,rb,rh,v33 in itertools.product((0.405*0.98,0.405*1.02),(499e3*.99,499e3*1.01),(10e3*.99,10e3*1.01),(1e6*.99,1e6*1.01),(3.22,3.32)):
    # falling: PG high -> hysteresis R sources current into SENSE (pull-up 10k in series)
    # node: (V-vs)/rt + (v33-vs)/(rh+10e3) = vs/rb  -> solve V for vs=vit
    vf = rt*(vit/rb - (v33-vit)/(rh+10e3)) + vit
    vr = rt*(vit/rb + vit/rh) + vit       # rising: PG low (0 V) -> rh sinks to 0
    res.append((vf,vr))
f=[a for a,b in res]; r=[b for a,b in res]
print(f'  falling trip {min(f):.2f}..{max(f):.2f} V   rising {min(r):.2f}..{max(r):.2f} V')
print('--- buck FB 68k/22k, VREF 0.8 V +-1.5%, R 1%')
vo=[0.8*k*(1+ra/rb) for k in (0.985,1.015) for ra in (68e3*.99,68e3*1.01) for rb in (22e3*.99,22e3*1.01)]
print(f'  VOUT {min(vo):.3f}..{max(vo):.3f} V  (ESP32 3.0-3.6 V, TLV803S trip max 2.99 V)')
print('--- buck inductor ripple (fsw 1.1 MHz [VERIFY LMR51610 variant], 22 uH -20%)')
for vin in (19.0,24.0,30.3):
    D=3.3/vin; dI=(vin-3.3)*D/(22e-6*0.8*1.1e6); print(f'  VIN {vin}: dI {dI*1000:.0f} mA, Ipk @0.65 A = {0.65+dI/2:.2f} A (HS limit min 1.25 A, Isat 2 A)')
print('--- 3V3 budget (worst case, mA)')
core={'ESP32-S3 TX peak (DS v1.8)':355,'THVD2410 #1 ICC+driver into 54R (2.5V/54R)':5.6+46.3,'THVD2410 #2 same':5.6+46.3,
      'TCA9555 standby w/ inputs low (SCPS200E)':1.3,'TCA9555 int. pull-ups x16 into low (3.3/100k)':16*0.033,
      'logic 1G/2G/08/123 ICC (10 uA ea, ~12 ICs)':0.12,'TPS3808+TLV803+PCF85063':0.006,'10k pull-ups held low (~20)':20*0.33,
      'LEDs 2x (3.3-1.9)/2.2k-1k':2.0,'1G123 Rext/Cext timing current':0.7}
exp={'THVD2410 #3 ICC+driver':5.6+46.3,'TCA6416A':0.015,'logic (6 ICs)':0.06,'pull-ups low (~8)':8*0.33,'IR TX LED via 2N7002 [VERIFY head]':30}
c=sum(core.values()); e=sum(exp.values())
for k,v in {**core,**exp}.items(): print(f'  {v:7.2f}  {k}')
print(f'  Core {c:.0f} mA + Expansion {e:.0f} mA = {c+e:.0f} mA vs LMR51610 1.0 A rating -> margin {(1-(c+e)/1000)*100:.0f}%')
pin=3.3*(c+e)/1000/0.85; print(f'  P_in {pin:.2f} W -> {pin/19*1000:.0f} mA from 24 V at 19 V (eta 85% [ESTIMATE])')
print('--- 24 V budget')
for name,fuse,loads in (('Core F1 JFC1206-1450FS 4.5A',4.5,{'4 ch hold 0.5 A':2.0,'RoomBus eFuse max 1.05*1.2':1.26,'J_AUX2 PTC hold':0.2,'buck input':0.14,'readback/UV dividers':0.002}),
                        ('Exp F1 JFC1206-1350FS 3.5A',3.5,{'4 ch hold 0.5 A':2.0,'J_AUX3 PTC 0.2 A':0.2,'readback':0.001})):
    s=sum(loads.values()); usable=fuse*0.75*0.9
    print(f'  {name}: load {s:.2f} A; usable continuous ~{usable:.2f} A (75% rating x 0.9 at 60C [VERIFY fuse derating curve]) -> {"OK" if s<=usable else "OVER"}  margin {(usable-s)/usable*100:.0f}%')
print('--- MOSFET dissipation DMPH6050SSD RDS(on) max 48 mOhm @-10V 25C, x1.5 hot [ESTIMATE]')
for name,i,r in (('Q1 rev-pol both halves parallel',3.46,0.024*1.5),('Q2 rail back-to-back (series)',2.0,0.096*1.5)):
    p=i*i*r; print(f'  {name}: I {i} A -> {p:.2f} W, dT {p*75:.0f} C (RthJA 75 C/W) -> TJ at 60 C amb {60+p*75:.0f} C')
print('--- TPS4H160 ILIM R_CL 1.2k: 0.8*2500/1200 =', round(0.8*2500/1200,3),'A; +-20% ->', round(0.8*2500/1200*0.8,2),'..',round(0.8*2500/1200*1.2,2),'A; inrush need 1.0 A -> min',round(0.8*2500/1200*0.8,2),'>1.0 OK')
print('--- TPS26600 ILIM 10k: 12k/10k = 1.2 A (0.95-1.05 A @12k scaled ->', round(1.2*0.95,2),'..',round(1.2*1.05,2),'A); RoomBus load spec 1.0 A [from RB-04]')
print('--- Hold-up 220 uF -20%: 24 V->19.2 V trip ->3V3 needs buck VIN >= ~4 V; energy for 3V3 at 0.6 A/0.85')
C=220e-6*0.8; 
for vt in (18.27,): pass
E=0.5*C*(19.2**2-5.0**2); t=E/(3.3*0.6/0.85); print(f'  after UV trip (19.2 V) to 5 V: {E*1000:.1f} mJ -> {t*1000:.1f} ms at full 3V3 load (outputs already off; eFuse SHDN=PG_24V)')
t2=E/(3.3*0.15/0.85); print(f'  at 150 mA (radio idle) {t2*1000:.1f} ms -> page program <=3 ms fits; sector erase 300 ms does NOT')
print('--- SMBJ3V3 crowbar: buck HS short, 24 V via L into +3V3; VC 7.3 V @50 A (10/1000) Vishay 88940')
print('  fuse 0466.500 clears at ~4-10x In in ms; TVS holds 3V3 at VC 7.3 V >> ESP32 abs max 3.6 V -> board damage likely, but outputs fail OFF (see §3)')
