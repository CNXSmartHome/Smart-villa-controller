"""SVC Family R8 — A8 candidate PCB A: Power / Output / Safety (bottom board of the 6M dual-stack common platform). Generated.
Basis: A3 schematic (5734e52) + Independent Reviewer Decision 2026-12-21 (R8_SCH_A4_ECO_DISPOSITION.md):
  ECO-1 (ACCEPT WITH CHANGES) edge-triggered SFL release, PG_24V and CPU_PRESENT in CLR, PRE inactive
  ECO-2 (ACCEPT WITH CHANGES -> digital OR selected after worst-case) IN_ANY = OR of the AND outputs
  ECO-4 (ACCEPT WITH CHANGES -> rev B passive network) TPS26600 SHDN default-OFF
  ECO-6 (ACCEPT WITH CHANGES, common 6M scope) common UV + common SFL, separate rail switch per driver
  ECO-7 (ACCEPT WITH CHANGES) rail-switch dV/dt control, values provisional (V-2 open)
  CPU_PRESENT (ACCEPT WITH CHANGES) default LOW on PCB A, into SFL and KA_CLR
  Common PCB platform (ACCEPT): Output 5-6 section = SVC-200 only (DNP on SVC-100)
A8 (reviewer A7 decision): RD-A8-01 driver-IN filter + fast-OFF, RD-A8-02 EN gated by seen-latches (missed latch = no output),
  RD-A8-03 eFuse MODE assembly options, RD-A8-05 ECO-5R option B (5 V buck + TPS7B86 + TLV431 clamp + latched crowbar), RD-A8-07 KEFA two-level terminals.
A7 (reviewer A6 decision): ECO-4C circuit-breaker mode (MODE open) as candidate; J_PWR loop-through not rated (EVT).
A6 (reviewer A5 decision): D-02 rev GSENSE ground-integrity detector, D-05 latched rail/KA loss (no automatic regain),
  T6 terminals (Phoenix PST + PTDA double connection), REQ-RB-1 accepted.
A5 (reviewer A4 decision): D-01 AC-coupled KA trigger, D-02 GND-referenced presence, D-04 B2B 2x34 guarded,
  D-05 local rail supervisors into TRIP, ECO-4C RoomBus eFuse via UVLO comparator (REQ-RB-1 proposed).
Not incorporated (REJECT AS PROPOSED, revised proposals in R8_SCH_A4_REVISED_ECO_PROPOSALS.md): ECO-3, ECO-5, ECO-9. ECO-8 deferred."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a8_common import *
LT3086_ = boxsym('LT3086-FE', left=[('10', 'IN', 'power_in'), ('11', 'IN', 'passive'), ('12', 'SHDN', 'input'), ('14', 'TRACK', 'input'), ('13', 'TEMP', 'output'), ('15', 'PWRGD', 'open_collector')], right=[('6', 'OUT', 'power_out'), ('7', 'OUT', 'passive'), ('5', 'SET', 'passive'), ('4', 'RPWRGD', 'passive'), ('2', 'IMON/ILIM', 'passive'), ('3', 'CDC', 'passive')], bottom=[('1', 'GND', 'power_in'), ('8', 'GND', 'passive'), ('9', 'GND', 'passive'), ('16', 'GND', 'passive'), ('17', 'EP', 'passive')])  # ADI LT3086 Rev C Pin Functions, FE16: IN 10,11 / OUT 6,7 / GND 1,8,9,16,EP17 / SET 5 / SHDN 12 / PWRGD 15 / RPWRGD 4 / IMON-ILIM 2 / CDC 3 / TEMP 13 / TRACK 14 (A14 IR-PWR-02 fix)
TPS2662_ = boxsym('TPS26624-DRC', left=[('1', 'IN', 'power_in'), ('2', 'UVLO', 'input'), ('3', 'OVP', 'input'), ('4', 'SHDN', 'input')], right=[('10', 'OUT', 'power_out'), ('9', 'FLT', 'open_collector'), ('7', 'ILIM', 'passive'), ('8', 'dVdT', 'passive')], bottom=[('5', 'RTN', 'power_in'), ('6', 'GND', 'passive'), ('11', 'EP', 'passive')])  # TI TPS2662 DRC0010 Table 6-1
s = Sheet('SVC Family R8 PCB A - Power / Output / Safety (common platform SVC-100 / SVC-200)', 'R8-SCH-C6-A8', 'CNX Smart Solutions Co., Ltd.', project='svc_pwr')
H.s = s
COLW = 380

# ================= 1. POWER INPUT, BUCK, SUPERVISORS (A3 unchanged; PWR-1, PWR-2, CB-1 open) =================
P = Placer(s, 20, 20, 20 + COLW, '1. 24 V input, reverse polarity, 5 V buck + TPS7B86 3V3 LDO, 3V3 clamp + latched crowbar (A8 ECO-5R option B), supervisors')
P.put(C2x2TB, s.ref('J'), 'J_PWR_AUX2 KF2EDGRH-5.08-2*2P + 2x KF2EDGKC-5.08-2P (front: 24V_IN, 0V; rear: AUX2 24V_FIELD, 0V) EVT: no loop-through', {'1': '24V_IN', '2': 'GND', '3': '24V_FIELD', '4': 'GND'}, FP['KF508_2'])
P.put(FUSE_, s.ref('F'), 'JFC1206-1450FS 4.5A 63V (PWR-1 open)', {'1': '24V_IN', '2': '24V_F'}, FP['F1812'])
TVSb(P, 'SMBJ33CA', '24V_F', 'GND', FP['SMB'])
q = s.ref('Q')
P.put(DPMOS_, q, 'DMPH6050SSD-13 (rev-pol, both halves parallel)', {'1': '24V_RAIL', '2': 'REV_G', '7': '24V_F', '8': '24V_F'}, FP['SO8'], {'LCSC': 'C5273044'}, unit=1)
P.put(DPMOS_, q, 'DMPH6050SSD-13', {'3': '24V_RAIL', '4': 'REV_G', '5': '24V_F', '6': '24V_F'}, FP['SO8'], unit=2)
DIO(P, DZ_, 'BZT52C12S', '24V_RAIL', 'REV_G', FP['SOD123'])
R(P, '47k', 'REV_G', 'GND')
CP(P, '220uF 50V VZH221M1HTR-1010 (bulk; 125C part TBD, A4 thermal)', '24V_RAIL', 'GND')
C(P, '100nF 50V', '24V_RAIL', 'GND', FP['C08'])
R(P, '100k', '24V_RAIL', 'V24_SENSE'); R(P, '10k', 'V24_SENSE', 'GND'); C(P, '100nF', 'V24_SENSE', 'GND')
P.put(FUSE_, s.ref('F'), '0466.500NRHF 0.5A very fast', {'1': '24V_RAIL', '2': '24V_BUCK'}, FP['F1206'])
C(P, '10uF 50V X5R', '24V_BUCK', 'GND', FP['C12']); C(P, '100nF 50V', '24V_BUCK', 'GND', FP['C08'])
P.put(LMR, s.ref('U'), 'LMR51610XDBVR (400 kHz)', {'5': '24V_BUCK', '4': 'BUCK_EN', '2': 'GND', '1': 'BUCK_CB', '6': 'BUCK_SW', '3': 'BUCK_FB'}, FP['SOT236'], {'LCSC': 'C20539658'})
R(P, '100k', '24V_BUCK', 'BUCK_EN'); R(P, '15k', 'BUCK_EN', 'GND')
C(P, '100nF 16V', 'BUCK_CB', 'BUCK_SW')
P.put(L_, s.ref('L'), 'FNR6045S220MT 22uH Isat 2A (5 V out [VERIFY L/COUT per SLUSEY1B table for 5 V])', {'1': 'BUCK_SW', '2': '+5V_BUCK'}, FP['L'])
R(P, '68k 1%', '+5V_BUCK', 'BUCK_FB'); R(P, '13k 1% (Vout ~5.0 V)', 'BUCK_FB', 'GND')
C(P, '22uF 50V X7R 2220 (+5V_BUCK, ECO-PWR-1 IR-PWR-01; LMR51610 Table 8-1 value kept)', '+5V_BUCK', 'GND', 'Capacitor_SMD:C_2220_5750Metric', MPN='FS55X226K500EHG', Manufacturer='PSA Prosperity Dielectrics', LCSC='C784103')
PFLAG(P, '+5V_BUCK')
P.put(LT3086_, s.ref('U'), 'LT3086EFE 3.3 V LDO (ECO-PWR-1 candidate; RSET 57.6k -> 3.28 V, ILIM 0.71 A, PWRGD 90 %)', {'10': '+5V_LDO', '11': '+5V_LDO', '12': '+5V_LDO', '1': 'GND', '8': 'GND', '9': 'GND', '16': 'GND', '17': 'GND', '6': '+3V3', '7': '+3V3', '5': 'LDO_SET', '4': 'LDO_RPG', '2': 'LDO_ILIM', '15': 'PG_3V3', '3': None, '13': 'LDO_TEMP', '14': None}, 'Package_SO:TSSOP-16-1EP_4.4x5mm_P0.65mm_EP3x3mm', {'MPN': 'LT3086EFE#TRPBF', 'Manufacturer': 'Analog Devices', 'LCSC': 'C670380'})
C(P, '2.2uF 50V X7R 1206 (LDO IN, after eFuse; ECO-PWR-1)', '+5V_LDO', 'GND', FP['C12'], MPN='CL31B225KBHNNNE', Manufacturer='Samsung Electro-Mechanics', LCSC='C50254')
CP(P, '150uF 6.3V polymer SP-Cap C9a (2 x 150 uF: C3 >= 7.05 x C5 worst case, A13-02)', '+3V3', 'GND', 'Capacitor_Tantalum_SMD:CP_EIA-7343-20_Kemet-V', MPN='EEFCX0J151YR', Manufacturer='Panasonic', LCSC='C178635')
C(P, '10uF 16V X7R (LDO OUT)', '+3V3', 'GND', FP['C08'])
# fast analog clamp (primary): TLV431B regulates +3V3 at 3.54-3.58 V via P-MOS shunt
R(P, '18.7k 0.1% (clamp divider)', '+3V3', 'CLAMP_REF'); R(P, '10k 0.1%', 'CLAMP_REF', 'GND')
P.put(TLV431_, s.ref('U'), 'TLV431BIDBZR (3V3 fast clamp ref)', {'1': 'CLAMP_REF', '2': 'CLAMP_G', '3': 'GND'}, FP['SOT23'])
R(P, '10k (clamp gate pull-up to source)', '+3V3', 'CLAMP_G')
P.put(PMOS_, s.ref('Q'), 'AO3401A (3V3 shunt clamp, pulse SOA [VERIFY])', {'1': 'CLAMP_G', '2': '+3V3', '3': 'CLAMP_D'}, FP['SOT23'])
R(P, '1R 1206 (shunt current limit)', 'CLAMP_D', 'GND', FP['R12'])
# independent cutoff + fault latch (secondary), powered from +5V_LATCH (24 V derived, independent of the buck/LDO)
R(P, '4.7k 0805 (latch supply from 24V_BUCK, ~4 mA: latch + base drive ~1 mA + zener bias)', '24V_BUCK', '+5V_LATCH', FP['R08']); DIO(P, DZ_, 'BZT52C5V1S', '+5V_LATCH', 'GND', FP['SOD123']); C(P, '1uF', '+5V_LATCH', 'GND')
PFLAG(P, '+5V_LATCH')
R(P, '76.8k 0.1% (OV sense)', '+3V3', 'OV_SNS'); R(P, '10k 0.1%', 'OV_SNS', 'GND')
P.put(TPS3700_, s.ref('U'), 'TPS3700DDCR (3V3 OV 3.43-3.51 V -> latch)', {'1': 'OVLATCH_OUTA', '2': 'GND', '3': '+5V_LATCH', '4': 'OV_SNS', '5': '+5V_LATCH', '6': 'OV_TRIP_N'}, FP['SOT236'])
R(P, '10k', '+5V_LATCH', 'OV_TRIP_N'); R(P, '100k', '+5V_LATCH', 'OVLATCH_OUTA'); C(P, '100nF', '+5V_LATCH', 'GND')
R(P, '100k (POR)', '+5V_LATCH', 'OV_POR_N'); C(P, '1uF (POR, latch cleared only by 24 V power cycle)', 'OV_POR_N', 'GND')
P.put(FF74, s.ref('U'), 'SN74LVC1G74DCTR (OV fault latch, VCC = +5V_LATCH)', {'2': 'GND', '1': 'GND', '7': 'OV_TRIP_N', '6': 'OV_POR_N', '5': 'OV_LATCH', '3': None, '8': '+5V_LATCH', '4': 'GND'}, FP['SSOP8'], {'MPN': 'SN74LVC1G74DCTR', 'Manufacturer': 'Texas Instruments', 'LCSC': 'C840104'})
R(P, '1k', 'OV_LATCH', 'CROWBAR_G'); R(P, '100k', 'CROWBAR_G', 'GND')
P.put(NMOSG_, s.ref('Q'), 'AO3400A (latched 3V3 crowbar)', {'1': 'CROWBAR_G', '2': 'GND', '3': '+3V3'}, FP['SOT23'])
R(P, '10k', 'OV_LATCH', 'OVEN_B'); R(P, '100k', 'OVEN_B', 'GND')
P.put(NPN_, s.ref('Q'), 'MMBT3904 (OV latch -> BUCK_EN low)', {'1': 'OVEN_B', '2': 'GND', '3': 'BUCK_EN'}, FP['SOT23'])
for _n in ('+5V_BUCK', '+5V_LATCH', 'OV_LATCH', 'CLAMP_G'): TPt(P, _n)
DIO(P, DZ_, 'SMBJ3V3-E3/5B (3V3 crowbar TVS)', '+3V3', 'GND', FP['SMB'], LCSC='C1974754')
P.put(TLV803, s.ref('U'), 'TLV803SDBZR (PG_3V3)', {'3': '+3V3', '1': 'GND', '2': 'PG_3V3'}, FP['SOT23'])
R(P, '10k', '+3V3', 'PG_3V3')
P.put(SUP_, s.ref('U'), 'TPS3808G01DBVR (24V UV, PWR-2 open)', {'1': 'PG_24V', '2': 'GND', '3': '+3V3', '4': None, '5': 'UV_SENSE', '6': '+3V3'}, FP['SOT236'])
R(P, '499k 1%', '24V_RAIL', 'UV_SENSE'); R(P, '10k 1%', 'UV_SENSE', 'GND'); R(P, '1M 1% (hyst)', 'PG_24V', 'UV_SENSE'); R(P, '10k', '+3V3', 'PG_24V')
for n in ('GND', '24V_RAIL', '24V_IN', '24V_F', '24V_BUCK'): PFLAG(P, n)   # A8: +3V3 driven by TPS7B86 OUT (power_out), no PWR_FLAG
for n in ('+3V3', '24V_RAIL', 'GND', 'PG_3V3', 'PG_24V'): TPt(P, n)
y1 = P.bottom()

# ================= 2. SAFETY: CPU_PRESENT, SFL (ECO-1), KEEP-ALIVE, RAIL SWITCHES (ECO-7) =================
P = Placer(s, 20, y1 + 25, 20 + COLW, '2. Safety: CPU_PRESENT, System Fault Latch (ECO-1 edge release), keep-alive, rail switches A (OUT1-4) and B (OUT5-6), ECO-7')
R(P, '100k (CPU_PRES1_N pull-up: absent/GND-loss = HIGH)', '+3V3', 'CPU_PRES1_N'); R(P, '100k (CPU_PRES2_N pull-up)', '+3V3', 'CPU_PRES2_N')
R(P, '1M (GSENSE pull-up: PCB B absent / pin open = fault)', '+3V3', 'GSENSE'); R(P, '1k', 'GSENSE', 'GSENSE_F'); C(P, '1nF C0G (TPS3700 input filter)', 'GSENSE_F', 'GND')
P.put(TPS3700_, s.ref('U'), 'TPS3700DDCR (D-02: OUTB low when PCB B GND > 0.396..0.404 V above PCB A GND)', {'1': 'TPS3700_OUTA', '2': 'GND', '3': 'TPS3700_INA', '4': 'GSENSE_F', '5': '+3V3', '6': 'GND_OK'}, FP['SOT236'])
R(P, '10k (GND_OK pull-up)', '+3V3', 'GND_OK'); R(P, '10k (INA+ unused: held above threshold)', '+3V3', 'TPS3700_INA'); R(P, '100k (OUTA unused pull-up)', '+3V3', 'TPS3700_OUTA'); C(P, '100nF', '+3V3', 'GND')
P.put(G08_, s.ref('U'), '74LVC1G08DBVR (CPU_PRESENT = PRES_OK & GND_OK)', {'1': 'PRES_OK', '2': 'GND_OK', '4': 'CPU_PRESENT', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G02_, s.ref('U'), '74LVC1G02GW (PRES_OK = NOR(PRES1_N, PRES2_N), D-02)', {'1': 'CPU_PRES1_N', '2': 'CPU_PRES2_N', '4': 'PRES_OK', '3': 'GND', '5': '+3V3'}, FP['SOT353'], {'LCSC': 'C353856'})
P.put(G11_, s.ref('U'), '74LVC1G11DBVR (PWR_OK = PG_3V3 & PG_24V & CPU_PRESENT)', {'1': 'PG_3V3', '3': 'PG_24V', '6': 'CPU_PRESENT', '4': 'PWR_OK', '2': 'GND', '5': '+3V3'}, FP['SOT236'])
R(P, '100k (KA_ARM pull-down)', 'KA_ARM', 'GND')
C(P, '10nF 50V X7R (D-01 AC coupling: only ARM edges trigger)', 'KA_ARM', 'KA_TRG')
R(P, '10k (KA_TRG discharge, tau 100us)', 'KA_TRG', 'GND')
R(P, '1k (limits input clamp current on ARM falling edge)', 'KA_TRG', 'KA_TRG_B')
for k, en in ((1, 'KA_EN1'), (2, 'KA_EN2')):
    u = s.ref('U')
    P.put(MS_, u, f'SN74LVC1G123DCTR (MS{k}, tW ~22ms)', {'1': 'GND', '2': 'KA_TRG_B', '3': 'KA_CLR', '5': en, '6': f'MS{k}_CX', '7': f'MS{k}_RCX'}, FP['SSOP8'], unit=1)
    P.put(MS_, u, 'SN74LVC1G123DCTR', {'4': 'GND', '8': '+3V3'}, FP['SSOP8'], unit=2)
    C(P, '220nF 25V X7R', f'MS{k}_CX', f'MS{k}_RCX'); R(P, '100k 1%', '+3V3', f'MS{k}_RCX'); C(P, '100nF', '+3V3', 'GND')
P.put(G11_, s.ref('U'), '74LVC1G11DBVR (KA_CLR = KA_KILL_N & SFL_OK & PWR_OK)', {'1': 'KA_KILL_N', '3': 'SFL_OK', '6': 'PWR_OK', '4': 'KA_CLR', '2': 'GND', '5': '+3V3'}, FP['SOT236'])
R(P, '100k (KA_KILL_N pull-down = killed until FW drives high)', 'KA_KILL_N', 'GND')
C(P, '100nF', '+3V3', 'GND')
# ECO-1: PRE inactive; release only on a rising CLK edge with D = FAULT_N & PWR_OK; CLR = TRIP_OK & PWR_OK
P.put(FF74, s.ref('U'), 'SN74LVC1G74DCTR (System Fault Latch, ECO-1)', {'2': 'SFL_D', '1': 'SFL_CLK', '7': '+3V3', '6': 'SFL_CLR_N', '5': 'SFL_OK', '3': None, '8': '+3V3', '4': 'GND'}, FP['SSOP8'], {'MPN': 'SN74LVC1G74DCTR', 'Manufacturer': 'Texas Instruments', 'LCSC': 'C840104'})
C(P, '100nF', '+3V3', 'GND')
P.put(G08_, s.ref('U'), '74LVC1G08DBVR (SFL_D = FAULT_N & PWR_OK)', {'1': 'OUT_FAULT_N', '2': 'PWR_OK', '4': 'SFL_D', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G11_, s.ref('U'), '74LVC1G11DBVR (SFL_CLR_N = TRIP_OK & PWR_OK & LATCH_OK, D-05)', {'1': 'TRIP_OK', '3': 'PWR_OK', '6': 'LATCH_OK', '4': 'SFL_CLR_N', '2': 'GND', '5': '+3V3'}, FP['SOT236'])
# D-05 (A6): 'seen' latches, cleared only with the SFL. Once KA_EN1 / rail A / rail B has been valid in this armed session,
# any loss clears the SFL (not blanked) -> no automatic regain; re-arm needs a fresh FLT_REL edge (FW-A4-1).
P.put(G11_, s.ref('U'), '74LVC1G11DBVR (LATCH_OK = DROPN_K & DROPN_A & DROPN_B)', {'1': 'DROPN_K', '3': 'DROPN_A', '6': 'DROPN_B', '4': 'LATCH_OK', '2': 'GND', '5': '+3V3'}, FP['SOT236'])
for _id, _clk, _ok, _var, _desc in (('K', 'KA_EN1', 'KA_EN1', {}, 'KA_EN1 seen'), ('A', 'RAILA_CLK', 'RAIL_OK_A', {}, 'rail A seen'), ('B', 'RAILB_CLK', 'RAIL_OK_B', V200, 'rail B seen')):
    if _id != 'K':
        _u = s.ref('U')
        P.put(G2G14_, _u, f'SN74LVC2G14DCKR (Schmitt clean-up of RAIL_OK_{_id} for CLK)', {'1': f'RAIL_OK_{_id}', '6': f'RAIL{_id}_CLKN'}, FP['SOT363'], dict(_var), unit=1)
        P.put(G2G14_, _u, 'SN74LVC2G14DCKR', {'3': f'RAIL{_id}_CLKN', '4': _clk}, FP['SOT363'], dict(_var), unit=2)
        P.put(G2G14_, _u, 'SN74LVC2G14DCKR', {'2': 'GND', '5': '+3V3'}, FP['SOT363'], dict(_var), unit=3)
    P.put(FF74, s.ref('U'), f'SN74LVC1G74DCTR ({_desc} latch, CLR = SFL_OK)', {'2': '+3V3', '1': _clk, '7': '+3V3', '6': 'SFL_OK', '5': f'SEEN_{_id}', '3': f'SEEN_{_id}_N', '8': '+3V3', '4': 'GND'}, FP['SSOP8'], dict(_var, MPN='SN74LVC1G74DCTR', Manufacturer='Texas Instruments', LCSC='C840104'))
    P.put(G32_, s.ref('U'), f'74LVC1G32DBVR (DROPN_{_id} = NOT seen OR still OK)', {'1': f'SEEN_{_id}_N', '2': _ok, '4': f'DROPN_{_id}', '3': 'GND', '5': '+3V3'}, FP['SOT235'], dict(_var))
    C(P, '100nF', '+3V3', 'GND', **_var)
R(P, '10k (DROPN_B pull-up: SVC-100 has no rail B latch)', '+3V3', 'DROPN_B')
P.put(G08_, s.ref('U'), '74LVC1G08DBVR (KA_BOTH = KA_EN1 & KA_EN2)', {'1': 'KA_EN1', '2': 'KA_EN2', '4': 'KA_BOTH', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
R(P, '47k', 'KA_BOTH', 'KA_DLY_RC'); C(P, '100nF (blanking 4.7ms tau)', 'KA_DLY_RC', 'GND')
DIO(P, DS_, 'BAT54WS (fast mask on KA drop)', 'KA_BOTH', 'KA_DLY_RC', FP['SOD323'])
P.put(G14_, s.ref('U'), '74LVC1G14DBVR (KA_DLY_N)', {'1': None, '2': 'KA_DLY_RC', '4': 'KA_DLY_N', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G08_, s.ref('U'), '74LVC1G08DBVR (FR_OK = FAULT_N & RAIL_OK, D-05)', {'1': 'OUT_FAULT_N', '2': 'RAIL_OK', '4': 'FR_OK', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G32_, s.ref('U'), '74LVC1G32DBVR (TRIP_OK = FR_OK | KA_DLY_N)', {'1': 'FR_OK', '2': 'KA_DLY_N', '4': 'TRIP_OK', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G08_, s.ref('U'), '74LVC1G08DBVR (RAIL_OK = RAIL_OK_A & RAIL_OK_B)', {'1': 'RAIL_OK_A', '2': 'RAIL_OK_B', '4': 'RAIL_OK', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
for _sfx, _rail, _var in (('A', '24V_OUT_SW', {}), ('B', '24V_OUT_SW_X', V200)):
    R(P, f'10k (RAIL_OK_{_sfx} pull-up; on SVC-100 rail B reads OK = not monitored, rail B absent)', '+3V3', f'RAIL_OK_{_sfx}')
    P.put(SUP_, s.ref('U'), f'TPS3808G01DBVR (rail {_sfx} monitor 17.8 V, D-05)', {'1': f'RAIL_OK_{_sfx}', '2': 'GND', '3': '+3V3', '4': f'RAIL{_sfx}_CT', '5': f'RAIL{_sfx}_SNS', '6': '+3V3'}, FP['SOT236'], dict(_var))
    R(P, '430k 1%', _rail, f'RAIL{_sfx}_SNS', **_var); R(P, '10k 1%', f'RAIL{_sfx}_SNS', 'GND', **_var)
    C(P, '100pF C0G (tD 0.75..1.75 ms)', f'RAIL{_sfx}_CT', 'GND', **_var); C(P, '100nF', '+3V3', 'GND', **_var)
R(P, '100k (FLT_REL pull-down)', 'FLT_REL', 'GND'); R(P, '10k', 'FLT_REL', 'FLT_REL_F'); C(P, '100nF (glitch filter)', 'FLT_REL_F', 'GND')
P.put(G14_, s.ref('U'), '74LVC1G14DBVR (Schmitt 1/2, ECO-1 clock)', {'1': None, '2': 'FLT_REL_F', '4': 'FLT_REL_N', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G14_, s.ref('U'), '74LVC1G14DBVR (Schmitt 2/2 -> SFL_CLK)', {'1': None, '2': 'FLT_REL_N', '4': 'SFL_CLK', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
C(P, '100nF', '+3V3', 'GND')
for sfx, rail_out, nm, var in (('', '24V_OUT_SW', 'A (OUT1-4)', {}), ('_X', '24V_OUT_SW_X', 'B (OUT5-6, SVC-200)', V200)):
    q = s.ref('Q')
    P.put(DPMOS_, q, f'DMPH6050SSD-13 (rail switch {nm}, back-to-back)', {'1': f'RAIL_S{sfx}', '2': f'RAIL_G{sfx}', '7': '24V_RAIL', '8': '24V_RAIL'}, FP['SO8'], dict(LCSC='C5273044', **var), unit=1)
    P.put(DPMOS_, q, 'DMPH6050SSD-13', {'3': f'RAIL_S{sfx}', '4': f'RAIL_G{sfx}', '5': rail_out, '6': rail_out}, FP['SO8'], dict(var), unit=2)
    R(P, '10k (gate pull-up, OFF default)', f'RAIL_S{sfx}', f'RAIL_G{sfx}', **var); DIO(P, DZ_, 'BZT52C12S', f'RAIL_S{sfx}', f'RAIL_G{sfx}', FP['SOD123'], **var)
    C(P, '1uF 50V X7R (ECO-7 Cgs, provisional)', f'RAIL_S{sfx}', f'RAIL_G{sfx}', FP['C08'], **var)
    C(P, '22nF 50V X7R (ECO-7 Cgd Miller, provisional)', f'RAIL_G{sfx}', rail_out, **var)
    R(P, '10k', f'RAIL_G{sfx}', f'RAIL_DRV{sfx}', **var)
    P.put(NPN_, s.ref('Q'), 'MMBT3904', {'1': f'RAIL_B{sfx}', '2': 'GND', '3': f'RAIL_DRV{sfx}'}, FP['SOT23'], dict(var))
    R(P, '4.7k', 'KA_EN2', f'RAIL_B{sfx}', **var); R(P, '100k', f'RAIL_B{sfx}', 'GND', **var)
    C(P, '10uF 50V', rail_out, 'GND', FP['C12'], **var); C(P, '100nF 50V', rail_out, 'GND', FP['C08'], **var)
    R(P, '100k', rail_out, f'RAIL_RB{sfx}'); R(P, '15k', f'RAIL_RB{sfx}', 'GND')     # populated on both: RAIL_RB_X reads 0 on SVC-100
    PFLAG(P, rail_out)
for n in ('KA_EN1', 'KA_EN2', 'SFL_OK', 'KA_CLR', 'PWR_OK', 'CPU_PRESENT', 'SFL_CLK', '24V_OUT_SW', 'KA_ARM', 'KA_TRG_B', 'RAIL_OK', 'TRIP_OK', 'KA_DLY_N', 'RAILA_SNS', 'OUT_FAULT_N', 'LATCH_OK', 'GND_OK', 'GSENSE'): TPt(P, n)
TPt(P, 'RAILB_SNS')  # DFT PT-05/06 (pad present on both variants)
y2 = P.bottom()

# ================= 3. OUTPUTS 1-4 (+ IN_ANY digital OR, ECO-2) =================
P = Placer(s, 20, y2 + 25, 20 + COLW, '3. OUT1-4 (both variants): AND gating, TPS4H160B (THER=HIGH), freewheel, readback; IN_ANY = digital OR (ECO-2)')
P.put(Q08_, s.ref('U'), '74LVC08APW,118 (INx = OUTx_CMD & EN_A)', {'1': 'OUT1_CMD', '2': 'EN_A', '3': 'AND_OUT1', '4': 'OUT2_CMD', '5': 'EN_A', '6': 'AND_OUT2',
    '9': 'OUT3_CMD', '10': 'EN_A', '8': 'AND_OUT3', '12': 'OUT4_CMD', '13': 'EN_A', '11': 'AND_OUT4', '14': '+3V3', '7': 'GND'}, FP['TSSOP14'], {'LCSC': 'C6053'})
P.put(G08_, s.ref('U'), '74LVC1G08DBVR (ARM_SEEN_A = SEEN_K & SEEN_A, RD-A8-02)', {'1': 'SEEN_K', '2': 'SEEN_A', '4': 'ARM_SEEN_A', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G11_, s.ref('U'), '74LVC1G11DBVR (EN_A = KA_EN1 & RAIL_OK_A & ARM_SEEN_A: a missed latch gives no output)', {'1': 'KA_EN1', '3': 'RAIL_OK_A', '6': 'ARM_SEEN_A', '4': 'EN_A', '2': 'GND', '5': '+3V3'}, FP['SOT236'])
C(P, '100nF', '+3V3', 'GND')
for k in range(1, 5):
    R(P, '100k', f'OUT{k}_CMD', 'GND'); R(P, '4.7k 1% (TI series R + RD-A8-01 ON filter)', f'AND_OUT{k}', f'DRV_IN{k}'); R(P, '100k', f'DRV_IN{k}', 'GND')
    C(P, '100nF 25V X7R 10% (RD-A8-01: reject >= 93 us at worst corner)', f'DRV_IN{k}', 'GND')
    DIO(P, DS_, 'BAT54WS (fast-OFF path)', f'FOFF{k}', f'DRV_IN{k}', FP['SOD323']); R(P, '220R (fast-OFF; 4ch peak ~50 mA < LVC08 GND rating)', f'FOFF{k}', f'AND_OUT{k}')
Q32_ = boxsym('74LVC32APW', left=[('1', '1A', 'input'), ('2', '1B', 'input'), ('4', '2A', 'input'), ('5', '2B', 'input'), ('9', '3A', 'input'), ('10', '3B', 'input'), ('12', '4A', 'input'), ('13', '4B', 'input')],
              right=[('3', '1Y', 'output'), ('6', '2Y', 'output'), ('8', '3Y', 'output'), ('11', '4Y', 'output'), ('14', 'VCC', 'power_in'), ('7', 'GND', 'power_in')])
P.put(Q32_, s.ref('U'), '74LVC32APW,118 (IN_ANY OR tree, ECO-2)', {'1': 'AND_OUT1', '2': 'AND_OUT2', '3': 'OR12', '4': 'AND_OUT3', '5': 'AND_OUT4', '6': 'OR34',
    '9': 'AND_OUT5', '10': 'AND_OUT6', '8': 'OR56', '12': 'OR12', '13': 'OR34', '11': 'OR1234', '14': '+3V3', '7': 'GND'}, FP['TSSOP14'], {'LCSC': 'C6087'})
P.put(G32_, s.ref('U'), '74LVC1G32DBVR (IN_ANY = OR1234 | OR56)', {'1': 'OR1234', '2': 'OR56', '4': 'IN_ANY', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
C(P, '100nF', '+3V3', 'GND')
P.put(TPS4H, s.ref('U'), 'TPS4H160BQPWPRQ1 (OUT1-4)', {'3': 'DRV_IN1', '4': 'DRV_IN2', '5': 'DRV_IN3', '6': 'DRV_IN4', '13': 'DRV_THER', '14': 'DRV_DIAG', '7': 'GND', '8': 'GND',
                                              '11': 'DRV_CL', '9': 'DRV_FLT', '10': 'DRV_CS', '20': '24V_OUT_SW', '21': '24V_OUT_SW', '22': '24V_OUT_SW', '23': '24V_OUT_SW',
                                              '27': 'OUT1', '28': 'OUT1', '25': 'OUT2', '26': 'OUT2', '17': 'OUT3', '18': 'OUT3', '15': 'OUT4', '16': 'OUT4',
                                              '1': 'GND', '12': 'GND', '29': 'GND', '2': None, '19': None, '24': None}, FP['HTSSOP28'], {'LCSC': 'C471053'})
R(P, '10k (THER=HIGH latch-off)', '+3V3', 'DRV_THER'); R(P, '10k (DIAG_EN high)', '+3V3', 'DRV_DIAG')
R(P, '1.2k 1% (R_CL -> 1.67A)', 'DRV_CL', 'GND'); R(P, '1k', 'DRV_CS', 'GND'); R(P, '4.7k (series, ECO-3 rejected: A3 wired-AND kept)', 'DRV_FLT', 'OUT_FAULT_N'); R(P, '47k (pull-up)', '+3V3', 'OUT_FAULT_N')
for k in range(1, 5):
    DIO(P, DS_, 'SS110-LTP (freewheel)', f'OUT{k}', 'GND', FP['SMA'], LCSC='C85691')
    R(P, '100k', f'OUT{k}', f'OUT{k}_RB'); R(P, '15k', f'OUT{k}_RB', 'GND')
P.put(C2x6TB, s.ref('J'), 'J_OUT_DI KF2EDGRH-5.08-2*6P + 2x KF2EDGKC-5.08-6P (front: OUT1-4, 0V, 0V; rear: KEYCARD, DI1-4, 0V)', {'1': 'OUT1', '2': 'OUT2', '3': 'OUT3', '4': 'OUT4', '5': 'GND', '6': 'GND', '7': 'KEYCARD_T', '8': 'DI1_T', '9': 'DI2_T', '10': 'DI3_T', '11': 'DI4_T', '12': 'GND'}, FP['KF508_6'])
for n in ('IN_ANY', 'EN_A'): TPt(P, n)
y3 = P.bottom()

# ================= 4. OUTPUTS 5-6 (SVC-200 variant) =================
X2 = 20 + COLW + 20
P = Placer(s, X2, 20, X2 + COLW, '4. OUT5-6 (SVC-200 only, DNP on SVC-100): AND gating, TPS4H160B ch1-2 used (ch3-4 unused per datasheet), rail switch B')
for k in (5, 6):
    R(P, '100k (populated both variants)', f'OUT{k}_CMD', 'GND'); R(P, '100k (AND_OUT pull-down, populated both)', f'AND_OUT{k}', 'GND')
    R(P, '4.7k 1% (TI series R + ON filter)', f'AND_OUT{k}', f'DRV_IN{k}', **V200); R(P, '100k', f'DRV_IN{k}', 'GND', **V200)
    C(P, '100nF 25V X7R 10% (RD-A8-01)', f'DRV_IN{k}', 'GND', **V200)
    DIO(P, DS_, 'BAT54WS (fast-OFF path)', f'FOFF{k}', f'DRV_IN{k}', FP['SOD323'], **V200); R(P, '220R (fast-OFF; 4ch peak ~50 mA < LVC08 GND rating)', f'FOFF{k}', f'AND_OUT{k}', **V200)
u = s.ref('U')
P.put(G08_, s.ref('U'), '74LVC1G08DBVR (ARM_SEEN_B = SEEN_K & SEEN_B)', {'1': 'SEEN_K', '2': 'SEEN_B', '4': 'ARM_SEEN_B', '3': 'GND', '5': '+3V3'}, FP['SOT235'], dict(V200))
P.put(G11_, s.ref('U'), '74LVC1G11DBVR (EN_B = KA_EN1 & RAIL_OK_B & ARM_SEEN_B)', {'1': 'KA_EN1', '3': 'RAIL_OK_B', '6': 'ARM_SEEN_B', '4': 'EN_B', '2': 'GND', '5': '+3V3'}, FP['SOT236'], dict(V200))
P.put(G2G08_, u, 'SN74LVC2G08DCTR (IN5/6 = OUTx_CMD & EN_B)', {'1': 'OUT5_CMD', '2': 'EN_B', '7': 'AND_OUT5'}, FP['SSOP8'], dict(V200), unit=1)
P.put(G2G08_, u, 'SN74LVC2G08DCTR', {'5': 'OUT6_CMD', '6': 'EN_B', '3': 'AND_OUT6'}, FP['SSOP8'], dict(V200), unit=2)
P.put(G2G08_, u, 'SN74LVC2G08DCTR', {'4': 'GND', '8': '+3V3'}, FP['SSOP8'], dict(V200), unit=3)
C(P, '100nF', '+3V3', 'GND', **V200)
P.put(TPS4H, s.ref('U'), 'TPS4H160BQPWPRQ1 (OUT5-6; IN3/IN4 to GND, OUT3/OUT4 open)', {'3': 'DRV_IN5', '4': 'DRV_IN6', '5': 'DRV_IN_U3', '6': 'DRV_IN_U4', '13': 'DRV_THER_X', '14': 'DRV_DIAG_X', '7': 'GND', '8': 'GND',
                                              '11': 'DRV_CL_X', '9': 'DRV_FLT_X', '10': 'DRV_CS_X', '20': '24V_OUT_SW_X', '21': '24V_OUT_SW_X', '22': '24V_OUT_SW_X', '23': '24V_OUT_SW_X',
                                              '27': 'OUT5', '28': 'OUT5', '25': 'OUT6', '26': 'OUT6', '17': None, '18': None, '15': None, '16': None,
                                              '1': 'GND', '12': 'GND', '29': 'GND', '2': None, '19': None, '24': None}, FP['HTSSOP28'], dict(LCSC='C471053', **V200))
R(P, '10k (unused IN3 to GND)', 'DRV_IN_U3', 'GND', **V200); R(P, '10k (unused IN4 to GND)', 'DRV_IN_U4', 'GND', **V200)
R(P, '10k (THER=HIGH)', '+3V3', 'DRV_THER_X', **V200); R(P, '10k (DIAG_EN high)', '+3V3', 'DRV_DIAG_X', **V200)
R(P, '1.2k 1% (R_CL)', 'DRV_CL_X', 'GND', **V200); R(P, '1k', 'DRV_CS_X', 'GND', **V200); R(P, '4.7k (series)', 'DRV_FLT_X', 'OUT_FAULT_N', **V200)
for k in (5, 6):
    DIO(P, DS_, 'SS110-LTP (freewheel)', f'OUT{k}', 'GND', FP['SMA'], LCSC='C85691', **V200)
    R(P, '100k', f'OUT{k}', f'OUT{k}_RB', **V200); R(P, '15k (populated both: RB reads 0 on SVC-100)', f'OUT{k}_RB', 'GND')
P.put(C2x3TB, s.ref('J'), 'J_OUT56_AUX3 KF2EDGRH-5.08-2*3P + 2x KF2EDGKC-5.08-3P (front: OUT5, OUT6, 0V; rear: AUX3 24V_FIELD3, 0V, -)', {'1': 'OUT5', '2': 'OUT6', '3': 'GND', '4': '24V_FIELD3', '5': 'GND', '6': None}, FP['KF508_3'], dict(V200))
y4 = P.bottom()

# ================= 5. IO EXPANDERS, MODEL ID, INPUTS =================
P = Placer(s, X2, y4 + 25, X2 + COLW, '5. TCA9555 #1 (0x24, A3 map) + TCA9555 #2 (0x25: OUT5/6 RB, rail B RB, MODEL_ID), DI, water, I2C pull-ups')
P.put(IOX_, s.ref('U'), 'TCA9555PWR #1 (addr 0x24)', {'1': 'IOX_INT_N', '22': 'I2C_SCL', '23': 'I2C_SDA', '24': '+3V3', '12': 'GND', '3': '+3V3', '2': 'GND', '21': 'GND',
                                                 '4': 'KEYCARD_IN', '5': 'DI1_IN', '6': 'DI2_IN', '7': 'DI3_IN', '8': 'DI4_IN', '9': 'SVC_BTN', '10': 'IN_ANY', '11': 'RAIL_RB',
                                                 '13': 'OUT1_RB', '14': 'OUT2_RB', '15': 'OUT3_RB', '16': 'OUT4_RB', '17': 'KA_EN1', '18': 'KA_EN2', '19': 'PG_24V', '20': 'SFL_OK'}, FP['TSSOP24'], {'LCSC': 'C465732'})
C(P, '100nF', '+3V3', 'GND')
P.put(IOX_, s.ref('U'), 'TCA9555PWR #2 (addr 0x25)', {'1': 'IOX_INT_N', '22': 'I2C_SCL', '23': 'I2C_SDA', '24': '+3V3', '12': 'GND', '3': 'GND', '2': 'GND', '21': '+3V3',
                                                 '4': 'OUT5_RB', '5': 'OUT6_RB', '6': 'RAIL_RB_X', '7': 'MODEL_ID0', '8': 'MODEL_ID1', '9': 'CPU_PRESENT', '10': 'PWR_OK', '11': 'PG_3V3',
                                                 '13': 'KA_CLR', '14': 'RB_PWR_FLT', '15': 'RAIL_OK_A', '16': 'RAIL_OK_B', '17': None, '18': None, '19': 'GND_OK', '20': 'LATCH_OK'}, FP['TSSOP24'], {'LCSC': 'C465732'})
C(P, '100nF', '+3V3', 'GND')
# Model ID straps (populate per variant): SVC-100 = ID0 low / ID1 high, SVC-200 = ID0 high / ID1 low
R(P, '10k (MODEL_ID0 pull-down)', 'MODEL_ID0', 'GND', **V100); R(P, '10k (MODEL_ID0 pull-up)', '+3V3', 'MODEL_ID0', **V200)
R(P, '10k (MODEL_ID1 pull-up)', '+3V3', 'MODEL_ID1', **V100); R(P, '10k (MODEL_ID1 pull-down)', 'MODEL_ID1', 'GND', **V200)
R(P, '4.7k', '+3V3', 'I2C_SDA'); R(P, '4.7k', '+3V3', 'I2C_SCL'); R(P, '10k', '+3V3', 'IOX_INT_N')
for nm in ('KEYCARD', 'DI1', 'DI2', 'DI3', 'DI4'):
    R(P, '10k (24V-tolerant series)', f'{nm}_T', f'{nm}_IN'); R(P, '10k', '+3V3', f'{nm}_IN')
    DIO(P, DS_, 'BAT54WS (clamp)', '+3V3', f'{nm}_IN', FP['SOD323'])
    C(P, '100nF', f'{nm}_IN', 'GND')
for nm in ('WATER1', 'WATER2'):
    R(P, '10k', f'{nm}_T', nm); R(P, '10k', '+3V3', nm); DIO(P, DS_, 'BAT54WS (clamp)', '+3V3', nm, FP['SOD323']); C(P, '100nF', nm, 'GND')
P.put(C2x4TB, s.ref('J'), 'J_PULSE_IR KF2EDGRH-3.81-2*4P + 2x KF2EDGKC-3.81-4P (front: W1, W2, 0V, -; rear: IR 24V, LED_K, RX, 0V [SVC-200 use])', {'1': 'WATER1_T', '2': 'WATER2_T', '3': 'GND', '4': None, '5': '24V_IR', '6': 'IR_LED_K', '7': 'IR_RX_T', '8': 'GND'}, FP['KF381_4'])
R(P, '10k (SVC_BTN pull-up; button on PCB B)', '+3V3', 'SVC_BTN')
y5 = P.bottom()

# ================= 6. ROOMBUS POWER + LINE (transceiver on PCB B) =================
X3 = X2 + COLW + 20
P = Placer(s, X3, 20, X3 + COLW, '6. RoomBus #1: TPS26600 eFuse with ECO-4C UVLO-comparator enable (no 3V3/PG dependency), line protection (termination/bias DIP on PCB B, LC-1)')
P.put(EFUSE, s.ref('U'), 'TPS26600PWPR (A8: MODE set by R_MODE assembly option; I_OL ~1.2A)', {'1': '24V_RAIL', '2': '24V_RAIL', '3': 'RB_UVLO', '5': 'GND', '6': 'RB_MODE', '7': 'RB_SHDN', '8': 'GND', '9': 'GND',
                                                                 '15': '24V_RB', '16': '24V_RB', '14': 'RB_PWR_FLT', '10': None, '11': 'RB_ILIM', '12': 'RB_DVDT', '17': 'GND', '4': None, '13': None}, FP['HTSSOP16'], {'LCSC': 'C544399'})
P.put(R_, s.ref('R'), 'R_MODE: DNP = circuit breaker auto-retry (EVT default) / 0R = current-limit auto-retry / 402k 1% = current-limit latch-off', {'1': 'RB_MODE', '2': 'GND'}, FP['R'], dnp=True)
R(P, '360k 1% (ECO-4C UVLO top)', '24V_RAIL', 'RB_UVLO')
for _k in 'ab': R(P, f'47k 1% (ECO-4C UVLO bottom {_k})', 'RB_UVLO', 'GND')
# SHDN: internal pull-up only (no control connection) - TP for DFT
C(P, '1uF 50V', '24V_RAIL', 'GND', FP['C08']); R(P, '10k 1% (12k/R -> 1.2A)', 'RB_ILIM', 'GND'); C(P, '22nF', 'RB_DVDT', 'GND')
R(P, '100k', '+3V3', 'RB_PWR_FLT'); C(P, '10uF 50V', '24V_RB', 'GND', FP['C12']); DIO(P, DZ_, 'SMBJ33A', '24V_RB', 'GND', FP['SMB'])
TVSb(P, 'SMAJ30CA', 'RB_A', 'GND', FP['SMA']); TVSb(P, 'SMAJ30CA', 'RB_B', 'GND', FP['SMA'])
# (A5 LC-1: termination/bias DIP network moved to PCB B front, a5_cpu.py)
P.put(C2x4TB, s.ref('J'), 'J_RB KF2EDGRH-3.81-2*4P + 2x KF2EDGKC-3.81-4P (front: in +24V, 0V, A, B; rear: daisy out, same)', {'1': '24V_RB', '2': 'GND', '3': 'RB_A', '4': 'RB_B', '5': '24V_RB', '6': 'GND', '7': 'RB_A', '8': 'RB_B'}, FP['KF381_4'])
for n in ('RB_A', 'RB_B', 'RB_PWR_FLT', '24V_RB', 'RB_SHDN', 'RB_UVLO'): TPt(P, n)
y6 = P.bottom()

# ================= 7. FIELD A / FIELD B LINES, AUX, IR (transceivers on PCB B) =================
P = Placer(s, X3, y6 + 25, X3 + COLW, '7. Field A (#2) and Field B (#3, SVC-200) line side protection (termination/bias DIP on PCB B, LC-1), AUX 24 V, IR head (SVC-200)')
for bus, jn, aux, var in (('FA', '2', '24V_FIELD', {}), ('FB', '3', '24V_FIELD3', V200)):
    P.put(PTC_, s.ref('F'), 'Series protection A: TBD (V-7 open) ' + V, {'1': f'{bus}_A_T', '2': f'{bus}_A'}, FP['F1206'], dict(var))
    P.put(PTC_, s.ref('F'), 'Series protection B: TBD (V-7 open) ' + V, {'1': f'{bus}_B_T', '2': f'{bus}_B'}, FP['F1206'], dict(var))
    TVSb(P, 'SMAJ30CA', f'{bus}_A', 'GND', FP['SMA'], **var); TVSb(P, 'SMAJ30CA', f'{bus}_B', 'GND', FP['SMA'], **var)
# (A5 LC-1: termination/bias DIP network moved to PCB B front, a5_cpu.py)
    if bus == 'FB':
        R(P, '100k (FB_A idle when DNP side)', 'FB_A', 'GND'); R(P, '100k (FB_B idle)', 'FB_B', 'GND')
    P.put(C2x4TB, s.ref('J'), f'J_BUS{jn} KF2EDGRH-3.81-2*4P + 2x KF2EDGKC-3.81-4P (front in / rear out: A, B, COM, SHLD) SHLD pass-through PCB trace, not bonded to GND; NOT ETHERNET / NO PoE', {'1': f'{bus}_A_T', '2': f'{bus}_B_T', '3': 'GND', '4': f'SHLD{jn}', '5': f'{bus}_A_T', '6': f'{bus}_B_T', '7': 'GND', '8': f'SHLD{jn}'}, FP['KF381_4'], dict(var))
    P.put(PTC_, s.ref('F'), 'PTC 0.2A hold (field 24V)', {'1': '24V_RAIL', '2': f'{aux}_P'}, FP['F1206'], dict(var))
    DIO(P, DS_, 'SS110 (no back-feed from field)', aux, f'{aux}_P', FP['SMA'], **var)
    # AUX terminal now on J_PWR_AUX2 (AUX2) / J_OUT56_AUX3 (AUX3)
    PFLAG(P, aux)
P.put(PTC_, s.ref('F'), 'PTC 0.1A hold (IR head 24V)', {'1': '24V_RAIL', '2': '24V_IR'}, FP['F1206'], dict(V200))
R(P, '100R', 'IR_TX', 'IR_G', **V200); R(P, '100k (populated both)', 'IR_G', 'GND')
P.put(NMOS_, s.ref('Q'), '2N7002 (IR LED sink, LED+R in head) ' + V, {'1': 'IR_G', '2': 'GND', '3': 'IR_LED_K'}, FP['SOT23'], dict(V200))
DIO(P, DZ_, 'SMAJ30A (IR sink clamp)', 'IR_LED_K', 'GND', FP['SMA'], **V200)
R(P, '1k (24V-tolerant)', 'IR_RX_T', 'IR_RX', **V200); R(P, '10k', '+3V3', 'IR_RX'); DIO(P, DS_, 'BAT54WS (clamp)', '+3V3', 'IR_RX', FP['SOD323'], **V200)
PFLAG(P, '24V_IR')
y7 = P.bottom()

# ================= 8. B2B =================
P = Placer(s, X3, y7 + 25, X3 + COLW, '8. B2B socket to PCB B (2x36 2.54 mm, guarded, GSENSE): every PCB B -> A safety line has a default on PCB A (A4 FMEA §B2B)')
P.put(C2x36, s.ref('J'), 'J_B2B socket 2x36 2.54mm 8.5mm gold (PCB A; mated board gap ~11.0 mm, B2B-1)', b2b_nets(), FP['B2B_A'])
y8 = P.bottom()

# ================= ECO-DEC-1 (RD-A10-04 candidate): one local 100 nF X7R per +3V3 IC without a dedicated capacitor =================
# Assignment: existing 16 x 100 nF were matched to their nearest IC on the A8 placement (greedy, see R8_A10_04_ECO_DEC_1.md);
# the ICs below get a new capacitor placed at their VCC pin in layout. Variant follows the IC.
P = Placer(s, X3, y8 + 25, X3 + COLW, '9. ECO-DEC-1 candidate: local decoupling 100 nF X7R 0603 per IC (place at the IC VCC pin)')
for _ic, _var in [["U9", ""], ["U10", ""], ["U11", ""], ["U13", ""], ["U16", ""], ["U17", ""], ["U18", ""], ["U19", ""], ["U23", ""], ["U26", "SVC-200 only (DNP on SVC-100)"], ["U27", ""], ["U29", ""], ["U30", ""], ["U31", ""], ["U33", "SVC-200 only (DNP on SVC-100)"], ["U35", ""], ["U36", ""], ["U37", ""], ["U38", ""], ["U39", ""], ["U40", ""], ["U42", "SVC-200 only (DNP on SVC-100)"], ["U44", "SVC-200 only (DNP on SVC-100)"], ["U46", ""], ["U47", ""]]:
    C(P, f'100nF (decoupling {_ic})', '+3V3', 'GND', **({'Variant': _var} if _var else {}))
y9 = P.bottom()

# ================= 10. ECO-PWR-1 candidate (RD-A13-02): TPS26624 input barrier, SMBJ6.0A source-side crowbar-to-F2, LT3086 support, 2nd polymer =================
P = Placer(s, X3, y9 + 25, X3 + COLW, '10. ECO-PWR-1 candidate: +5V_BUCK TVS (HS-short -> F2 clears), TPS26624 OVP/ILIM barrier, LT3086 programming, C9b')
DIO(P, DZ_, 'SMBJ6.0A-Q (+5V_BUCK clamp: buck HS short -> F2 opens; IR-PWR-01)', '+5V_BUCK', 'GND', FP['SMB'], MPN='SMBJ6.0A-Q', Manufacturer='BOURNS', LCSC='C1518355')
P.put(TPS2662_, s.ref('U'), 'TPS26624DRCR eFuse (OVP 5.74-5.98 V, UVLO 4.4-4.6 V, ILIM 0.84-0.93 A latch-off)', {'1': '+5V_BUCK', '2': 'EF_UVLO', '3': 'EF_OVP', '4': 'EF_SHDN', '5': 'GND', '6': 'GND', '11': 'GND', '10': '+5V_LDO', '9': 'EF_FLT_N', '7': 'EF_ILIM', '8': 'EF_DVDT'}, 'Package_SON:VSON-10-1EP_3x3mm_P0.5mm_EP1.65x2.4mm', {'MPN': 'TPS26624DRCR', 'Manufacturer': 'Texas Instruments', 'LCSC': 'C1879891'})
R(P, '73.2k 1% (eFuse divider top)', '+5V_BUCK', 'EF_UVLO'); R(P, '6.04k 1%', 'EF_UVLO', 'EF_OVP'); R(P, '20.5k 1%', 'EF_OVP', 'GND')
R(P, '100k (SHDN pull-up)', '+5V_BUCK', 'EF_SHDN'); R(P, '7.5k 1% (ILIM 0.88 A)', 'EF_ILIM', 'GND'); C(P, '10nF (dVdT 1.0 ms)', 'EF_DVDT', 'GND')
R(P, '100k (FLT pull-up)', '+3V3', 'EF_FLT_N'); TPt(P, 'EF_FLT_N'); TPt(P, '+5V_LDO')
R(P, '57.6k 0.1% (LT3086 RSET -> 3.28 V)', 'LDO_SET', 'GND'); C(P, '22nF (CSET soft-start 6.1 ms)', 'LDO_SET', 'GND')
R(P, '1.13k 1% (RMON: ILIM 0.68-0.74 A)', 'LDO_ILIM', 'GND'); R(P, '1k (ILIM RC, required < 1 A)', 'LDO_ILIM', 'LDO_ILIM_RC'); C(P, '10nF (ILIM RC)', 'LDO_ILIM_RC', 'GND')
R(P, '51.1k 1% (RPWRGD 90 %)', 'LDO_RPG', 'GND'); TPt(P, 'LDO_TEMP')
CP(P, '150uF 6.3V polymer SP-Cap C9b (2nd of 2)', '+3V3', 'GND', 'Capacitor_Tantalum_SMD:CP_EIA-7343-20_Kemet-V', MPN='EEFCX0J151YR', Manufacturer='Panasonic', LCSC='C178635')
y10 = P.bottom()

s.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'candidates', 'a13_pwr1', 'svc_pwr_pwr1.kicad_sch'), comments=(
    'Generated from gen/a13_pwr1_candidate.py - RD-A13-02 ECO-PWR-1 candidate (baseline + ECO-DEC-1 + ECO-PWR-1), NOT baseline',
    'A8 candidate: A7 + RD-A8-01/02/03/05/07 (filter, seen-gated EN, MODE options, OVP option B + crowbar, KEFA terminals); A7: A6 + ECO-4C MODE open (circuit breaker), J_PWR no loop-through (EVT); A6: A5 + D-02 GSENSE, D-05 seen-latches, T6 PST/PTDA terminals; A5: D-01 KA AC trigger, D-02 GND presence, D-04 B2B 2x34, D-05 rail supervisors, ECO-4C; ECO-3/5/9 not incorporated; ECO-7 values provisional',
    'Field Variant = SVC-200 only / SVC-100 only; parts without it are populated on both',
    'PCB fabrication NO-GO / Energizing NO-GO / No production tag'))
print('PCB A parts', len(s.parts), 'pins', len(s.intended))
