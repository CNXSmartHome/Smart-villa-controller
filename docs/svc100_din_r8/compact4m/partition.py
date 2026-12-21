"""Partition the R8 Core netlist (generator intent, schematic 5734e52) into a Power/Output/Safety board (PWR, bottom)
and a CPU/Communication/HMI board (CPU, top) and estimate the area each needs. Footprint courtyard areas from
calc/placement_a2.py. Field terminals are counted separately (edge length)."""
import json, csv, os, re, collections, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'docs/svc100_din_r8/calc'))
intent = json.load(open(f'{ROOT}/hardware/kicad/r8_claude/svc_core.kicad_sch.intended.json'))
nets = collections.defaultdict(set)
for k, n in intent.items():
    if k.startswith('#') or n is None: continue
    ref = k.split(':')[0]; nets[ref].add(n)
bom = list(csv.DictReader(open(f'{ROOT}/hardware/kicad/r8_claude/reports/svc_core_bom.csv')))
fp_of = {}; val_of = {}
for r in bom:
    for ref in r['References'].split(): fp_of[ref] = r['Footprint']; val_of[ref] = r['Value']
A = {'R_0603':2.9,'C_0603':2.9,'R_0805':4.6,'C_0805':4.6,'C_1206':7.8,'Fuse_1206':7.8,'LED_0603':2.9,'D_SOD-323':4.4,
     'D_SMA':22.0,'D_SMB':32.0,'SOT-23-5':9.5,'SOT-23-6':9.5,'SOT-23':9.0,'SSOP-8':12.0,'VSSOP-8':8.5,'TSSOP-8':18.0,
     'TSSOP-14':38.0,'TSSOP-24':56.0,'SOIC-8':37.0,'HTSSOP-16':38.0,'HTSSOP-28':64.0,'CP_Elec_10x10':121.0,
     'L_Changjiang':49.0,'Crystal_SMD_2012':4.5,'CP_Radial_D6.3':46.0,'SW_Push_1P1T_XKB':38.0,'SW_DIP':95.0,
     'PinHeader_2x09':120.0,'USB_C_Receptacle':85.0,'ESP32-S3-WROOM-1':(18*25.5+18*6),'TestPoint':3.0}
def area(fp):
    for k, v in A.items():
        if k in fp: return v
    return None
CPU_NETS = re.compile(r'^(USB_|ESP_EN|BOOT|GPIO3|U0|IO36|LED|RTC_|OSC|XTAL|I2C_|IOX_INT|SW_|SERVICE|STATUS|BTN)')
cpu_refs = set()
for ref, ns in nets.items():
    v = val_of.get(ref, '')
    if 'ESP32' in v or 'USB' in v or 'PCF85063' in v or 'CJK08' in v or 'supercap' in v or v in ('RESET', 'BOOT/SET', 'SERVICE') or 'LED' in v:
        cpu_refs.add(ref); continue
    if ns and all(CPU_NETS.match(n) or n in ('+3V3', 'GND') for n in ns) and not ns <= {'+3V3', 'GND'}:
        cpu_refs.add(ref)
term = [r for r in fp_of if any(k in fp_of[r] for k in ('MSTBA', 'MKDS', 'MC_1,5', 'PinHeader'))]
res = {'PWR': 0.0, 'CPU': 0.0}; cnt = {'PWR': 0, 'CPU': 0}; bulky = {'PWR': 0.0, 'CPU': 0.0}
for ref, fp in fp_of.items():
    if ref in term: continue
    a = area(fp)
    if a is None: print('no area', ref, fp); continue
    side = 'CPU' if ref in cpu_refs else 'PWR'
    big = any(k in fp for k in ('D_SMA', 'D_SMB', 'CP_Elec', 'L_Chang', 'HTSSOP', 'SOIC-8', 'Fuse', 'SW_DIP', 'USB_C', 'ESP32'))
    res[side] += a; cnt[side] += 1; bulky[side] += a if big else 0
eco_add = 25 * 6.0 + 6 * 20.0          # ECO-1..9 on Core: ~25 small parts + 6 x 2512 / PTC [ESTIMATE]
res['PWR'] += eco_add; cnt['PWR'] += 31
for s in res:
    small = res[s] - bulky[s]
    need_1side = bulky[s] / 0.30 + small / 0.40
    need_c = bulky[s] / 0.30 + small * 0.4 / 0.40          # Option C: 60 % of small passives moved to the bottom side
    print(f'{s}: {cnt[s]} parts, courtyard {res[s]:.0f} mm2 (bulky {bulky[s]:.0f}) -> routable need single-side {need_1side:.0f} mm2, '
          f'with bottom-side passives (top need) {need_c:.0f} mm2')
print('CPU refs:', ' '.join(sorted(cpu_refs, key=lambda r: (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r) or 0)))))
print('terminals:', ' '.join(sorted(term)))
