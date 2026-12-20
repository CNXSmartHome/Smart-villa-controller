"""R7G RD-186 budgetary cost model (USD). Prices: 'D' = distributor price seen 2026-12-20 (snapshot), 'E' = engineering estimate (typical band).
Not a quotation. Columns = price per unit at build qty 10/100/500/1000."""
import csv,json
Q=[10,100,500,1000]
def L(name,qty,p,src,board='main',var='both'): return dict(item=name,qty=qty,p=p,src=src,board=board,var=var)
items=[
 L('ESP32-WROOM-32UE-N4 (U2)',1,[3.69,3.40,3.20,3.08],'D'),
 L('Omron G5NB-1A4-EL-HA DC5 (K1-K4)',4,[3.00,2.50,2.20,2.00],'E (EL-HA price not found; G5NB-1A4 ~1.9-2.1)'),
 L('Mean Well IRM-10-5 (PS1)',1,[6.70,6.60,5.50,4.80],'D 10/100; E 500/1000'),
 L('Littelfuse TMOV14RP300E (RV1)',1,[0.95,0.75,0.71,0.70],'D'),
 L('Schurter 3403.0279.11 UMT-H (F1,F2)',2,[1.40,1.20,1.10,1.05],'D'),
 L('Phoenix MKDS 1,5/9-5,08 (J1)',1,[3.20,2.80,2.50,2.30],'E'),
 L('Phoenix PT 1,5/3-3,5-H (J2)',1,[1.30,1.10,1.00,0.95],'E'),
 L('Phoenix PT 1,5/8-3,5-H (J3)',1,[3.00,2.60,2.40,2.20],'E'),
 L('GCT USB4105-GF-A (J5)',1,[0.75,0.60,0.50,0.45],'E'),
 L('JST B10B-PH-K-S (J6)',1,[0.30,0.22,0.18,0.15],'E'),
 L('Amphenol 20021511-00016T4LF (J9)',1,[1.00,0.85,0.75,0.70],'E','main','lan'),
 L('JP1 header + shunt',1,[0.15,0.10,0.08,0.07],'E'),
 L('ICs: CH340C, THVD1406, AP63203, TPS2553, 2x TLV803, 74LVC1G123',1,[3.60,3.00,2.70,2.50],'E'),
 L('LAN-side ICs on main: TPS22918, 74LVC125',1,[0.70,0.55,0.48,0.45],'E','main','lan'),
 L('Optocouplers LTV-817S (U11-U15)',5,[0.12,0.09,0.08,0.07],'E'),
 L('Discretes: FETs/BJTs/diodes/TVS/PTC (~40 parts)',1,[3.20,2.40,2.00,1.80],'E'),
 L('Inductor XAL4030-472',1,[1.10,0.90,0.80,0.75],'E'),
 L('Electrolytics FK 470u + 100u',1,[0.70,0.55,0.45,0.40],'E'),
 L('MLCC + resistors (~110 parts incl. 1 W 2512)',1,[2.20,1.40,1.10,0.95],'E'),
 L('Main PCB 6L 100x85 (fab)',1,[8.00,3.50,2.60,2.30],'E (panelised)'),
 L('Main PCB assembly SMT 2 sides + selective THT, setup amortised',1,[25.0,7.0,4.0,3.2],'E'),
 L('HMI PCB 2L + parts (6 LED, 6 R, B3U, PH header)',1,[3.50,1.60,1.20,1.00],'E','hmi'),
 L('HMI assembly + 10-way PH cable assembly',1,[6.00,2.20,1.50,1.30],'E','hmi'),
 L('LAN adapter PCB 2L + parts (Amphenol, 2x socket, 2 caps)',1,[4.50,2.60,2.10,1.90],'E','lan','lan'),
 L('WIZnet WIZ850io',1,[17.46,15.21,14.38,14.00],'D 10/100/500; E 1000','lan','lan'),
 L('16-way 1.27 mm IDC ribbon assembly',1,[2.50,1.60,1.30,1.10],'E','lan','lan'),
 L('Antenna FPC + 1.13 mm U.FL cable',1,[2.50,1.80,1.50,1.30],'E (part per BOM to confirm)','mech'),
 L('Enclosure set (base, cover, foot, button) - print 10/100, moulded 500/1000 incl. tooling USD 15k amortised over 1000',1,[25.0,15.0,16.5,16.5],'E','mech'),
 L('LAN bracket (print 10/100, moulded later)',1,[3.00,2.00,1.80,1.50],'E','mech','lan'),
 L('LAN blank insert',1,[1.50,0.80,0.30,0.25],'E','mech','wifi'),
 L('Screws M3x14 x3, inserts, Formex barrier, label',1,[1.50,1.00,0.80,0.70],'E','mech'),
 L('Functional test (SELV jig) + hi-pot (lab station), jig USD 1.5k amortised',1,[20.0,4.0,2.0,1.5],'E','test'),
 L('Packaging + manual',1,[1.50,1.00,0.80,0.70],'E','pack'),
]
rows=[]; tot={v:[0]*4 for v in ('wifi','lan')}
for it in items:
    for v in ('wifi','lan'):
        if it['var'] in ('both',v):
            for i in range(4): tot[v][i]+=it['qty']*it['p'][i]
    rows.append([it['item'],it['qty'],it['board'],it['var'],it['src']]+[round(it['qty']*x,2) for x in it['p']])
with open('R7G_cost_model.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['item','qty/unit','group','variant','source']+[f'ext USD @{q}' for q in Q])
    w.writerows(rows)
    for v in ('wifi','lan'): w.writerow([f'TOTAL {v.upper()} per unit','','','','']+[round(x,2) for x in tot[v]])
json.dump({v:[round(x,2) for x in tot[v]] for v in tot},open('R7G_cost_totals.json','w'))
print({v:[round(x,2) for x in tot[v]] for v in tot})
# bucket shares at 1000
b={}
for it in items:
    if it['var'] in ('both','lan'): b[it['board']]=b.get(it['board'],0)+it['qty']*it['p'][3]
print('LAN@1000 by group',{k:round(v,2) for k,v in b.items()})
