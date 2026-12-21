"""A2 4-layer block-placement size/density estimate (no routing). Courtyard areas are nominal
KiCad courtyard footprints (mm^2, incl. 0.25 mm courtyard). Block utilisation factor: fraction of
block area occupied by courtyards that a 4-layer board with 0.127/0.127 mm rules and 0.3 mm vias can
route; 0.40 for logic/RF-free blocks, 0.30 for power/connector blocks, ESP32 keep-out handled separately."""
import csv, os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
A={'R_0603':2.9,'C_0603':2.9,'R_0805':4.6,'C_0805':4.6,'C_1206':7.8,'Fuse_1206':7.8,'LED_0603':2.9,'D_SOD-323':4.4,
   'D_SMA':22.0,'D_SMB':32.0,'SOT-23-5':9.5,'SOT-23-6':9.5,'SOT-23':9.0,'SSOP-8':12.0,'VSSOP-8':8.5,'TSSOP-8':18.0,
   'TSSOP-14':38.0,'TSSOP-24':56.0,'SOIC-8':37.0,'HTSSOP-16':38.0,'HTSSOP-28':64.0,'CP_Elec_10x10':121.0,
   'L_Changjiang':49.0,'Crystal_SMD_2012':4.5,'CP_Radial_D6.3':46.0,'SW_Push_1P1T_XKB':38.0,'SW_DIP':95.0,
   'PinHeader_2x09':120.0,'USB_C_Receptacle':85.0,'MSTBA_2,5_4':220.0,'MSTBA_2,5_2':115.0,'MKDS-1,5-6':300.0,
   'MPT-0,5-3':40.0,'MC_1,5_4':170.0,'MC_1,5_3':130.0,'ESP32-S3-WROOM-1':(18*25.5+18*6),'TestPoint':3.0}
def area(fp):
    for k,v in A.items():
        if k in fp: return v
    raise KeyError(fp)
for b,target in (('svc_core',(75,60)),('svc_expansion',(75,45))):
    rows=list(csv.DictReader(open(f'{ROOT}/hardware/kicad/r8_claude/reports/{b}_bom.csv')))
    conn=sum(int(r['Qty'])*area(r['Footprint']) for r in rows if any(k in r['Footprint'] for k in ('MSTBA','MKDS','MPT','MC_1,5','USB_C','PinHeader')))
    esp=sum(int(r['Qty'])*area(r['Footprint']) for r in rows if 'ESP32' in r['Footprint'])
    pw=sum(int(r['Qty'])*area(r['Footprint']) for r in rows if any(k in r['Footprint'] for k in ('D_SMA','D_SMB','CP_Elec','L_Chang','HTSSOP','SOIC-8','Fuse')))
    rest=sum(int(r['Qty'])*area(r['Footprint']) for r in rows)-conn-esp-pw
    need=conn/0.55+esp+pw/0.30+rest/0.40
    W,H=target; n=sum(int(r['Qty']) for r in rows)
    print(f'{b}: {n} parts | connectors {conn:.0f} mm2, ESP32+antenna keep-out {esp:.0f}, power {pw:.0f}, small {rest:.0f}')
    print(f'   routable area needed ~{need:.0f} mm2 single-side; target {W}x{H} = {W*H} mm2 -> {"FITS" if need<=W*H else "DOES NOT FIT"} ({need/(W*H)*100:.0f}% of target)')
    print(f'   single-side min square-ish board ~{need**0.5:.0f} x {need**0.5:.0f} mm; with bottom-side passives (2-side SMT) ~{(need*0.75)**0.5:.0f} mm square')
print('--- edge-length check (pluggable/screw terminals along two DIN-facing edges, 3 mm gap each)')
EDGE={'svc_core':[('J1 PWR 4P 5.08',20.3),('J6 RB1 4P 5.08',20.3),('J7 RB2 4P 5.08',20.3),('J2 OUT 6P 5.08',30.5),('J4 DI 6P 5.08',30.5),
                  ('J8 BUS2A 4P 3.81',15.2),('J9 BUS2B 4P 3.81',15.2),('J10 AUX2 2P 5.08',10.2),('J5 PULSE 3P 3.81',11.4)],
      'svc_expansion':[('J1 PWR 4P',20.3),('J3 OUT 6P',30.5),('J4 BUS3A',15.2),('J5 BUS3B',15.2),('J6 AUX3 2P',10.2),('J7 IR 4P 3.81',15.2)]}
for b,l in EDGE.items():
    L=sum(x for _,x in l)+3*len(l); print(f'  {b}: {L:.0f} mm of terminal edge -> 2 edges of >= {L/2+8:.0f} mm (8 mm corner/clip allowance)')
    inner={'svc_core':6003,'svc_expansion':3070}[b]
    for W,H in ((105,70),(105,65),(90,60),(75,60)):
        if L/2+8<=W:
            print(f'     {W}x{H}: interior {W*(H-20)} mm2 vs need {inner} (1-side) / {inner*0.75:.0f} (2-side passives) ->',
                  '1-side OK' if W*(H-20)>=inner else ('2-side OK' if W*(H-20)>=inner*0.75 else 'no'))
        else:
            print(f'     {W}x{H}: terminal edge too short')
print('--- A3: DIN module study (1 module = 17.5-18 mm; PCB width = n x 17.5 - 4 mm walls [ASSUMPTION]; depth 70/80/86 mm options)')
need_core_total, need_core_inner, edge_core = 9731, 6004, 201
for n in (6, 8, 9):
    W = n * 17.5 - 4
    for H in (70, 80, 86):
        edge_ok = 2 * W >= edge_core + 16
        inner = W * (H - 20)
        one = inner >= need_core_inner; two = inner >= need_core_inner * 0.75
        print(f'  {n}M  {W:.0f} x {H} mm: edge {2*W:.0f} mm (need {edge_core+16}) {"OK" if edge_ok else "SHORT"}; '
              f'interior {inner:.0f} mm2 vs {need_core_inner} -> {"1-side OK" if one else ("2-side OK" if two else "NO")}; '
              f'utilisation 1-side {need_core_total/(W*H)*100:.0f} %')
