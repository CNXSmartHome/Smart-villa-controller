"""SVC Family R8 — Core board (SVC-100) schematic, generated. Rev: R8-SCH-C6-A (draft for schematic review).
Source of truth for the design intent: docs/svc100_din_r8/R8_SCH_CORRECTIONS_C6.md + R8_BUILDING_BUS_PHY_REVIEW.md (Rev B)."""
import sys
sys.path.insert(0, '' + __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '')
from common import *
s = Sheet('SVC Family R8 Core (SVC-100) - EVT schematic draft', 'R8-SCH-C6-A2', 'CNX Smart Solutions Co., Ltd.', project='svc_core')
H.s = s
# block layout on A0 (1189 x 841 mm)
COLW = 380
# ================= 1. POWER INPUT, BUCK, SUPERVISORS =================
P = Placer(s, 20, 20, 20 + COLW, '1. 24 V input, reverse polarity, 3V3 buck, OVP crowbar, supervisors (C6 §5.3/5.4)')
P.put(C04, s.ref('J'), 'J_PWR 24V SELV in', {'1': '24V_IN', '2': '24V_IN', '3': 'GND', '4': 'GND'}, FP['P508_4'])
P.put(FUSE_, s.ref('F'), 'JFC1206-1450FS 4.5A 63V', {'1': '24V_IN', '2': '24V_F'}, FP['F1812'])
TVSb(P, 'SMBJ33CA', '24V_F', 'GND', FP['SMB'])
q = s.ref('Q')
P.put(DPMOS_, q, 'DMPH6050SSD-13 (rev-pol, both halves parallel)', {'1': '24V_RAIL', '2': 'REV_G', '7': '24V_F', '8': '24V_F'}, FP['SO8'], {'LCSC': 'C5273044'}, unit=1)
P.put(DPMOS_, q, 'DMPH6050SSD-13', {'3': '24V_RAIL', '4': 'REV_G', '5': '24V_F', '6': '24V_F'}, FP['SO8'], unit=2)
DIO(P, DZ_, 'BZT52C12S', '24V_RAIL', 'REV_G', FP['SOD123'])
R(P, '47k', 'REV_G', 'GND')
CP(P, '220uF 50V VZH221M1HTR-1010 (hold-up)', '24V_RAIL', 'GND')
C(P, '100nF 50V', '24V_RAIL', 'GND', FP['C08'])
R(P, '100k', '24V_RAIL', 'V24_SENSE'); R(P, '10k', 'V24_SENSE', 'GND'); C(P, '100nF', 'V24_SENSE', 'GND')
P.put(FUSE_, s.ref('F'), '0466.500NRHF 0.5A very fast (crowbar clears)', {'1': '24V_RAIL', '2': '24V_BUCK'}, FP['F1206'])
C(P, '10uF 50V X5R', '24V_BUCK', 'GND', FP['C12']); C(P, '100nF 50V', '24V_BUCK', 'GND', FP['C08'])
P.put(LMR, s.ref('U'), 'LMR51610XDBVR', {'5': '24V_BUCK', '4': 'BUCK_EN', '2': 'GND', '1': 'BUCK_CB', '6': 'BUCK_SW', '3': 'BUCK_FB'}, FP['SOT236'], {'LCSC': 'C20539658'})
R(P, '100k', '24V_BUCK', 'BUCK_EN'); R(P, '15k', 'BUCK_EN', 'GND')
C(P, '100nF 16V', 'BUCK_CB', 'BUCK_SW')
P.put(L_, s.ref('L'), 'FNR6045S220MT 22uH Isat 2A', {'1': 'BUCK_SW', '2': '+3V3'}, FP['L'])
R(P, '68k 1%', '+3V3', 'BUCK_FB'); R(P, '22k 1%', 'BUCK_FB', 'GND')
C(P, '22uF 16V', '+3V3', 'GND', FP['C12']); C(P, '22uF 16V', '+3V3', 'GND', FP['C12'])
DIO(P, DZ_, 'SMBJ3V3-E3/5B (3V3 crowbar TVS)', '+3V3', 'GND', FP['SMB'], LCSC='C1974754')
P.put(TLV803, s.ref('U'), 'TLV803SDBZR (PG_3V3)', {'3': '+3V3', '1': 'GND', '2': 'PG_3V3'}, FP['SOT23'])
R(P, '10k', '+3V3', 'PG_3V3')
P.put(SUP_, s.ref('U'), 'TPS3808G01DBVR (24V UV 19.2V fall / 20.8V rise)', {'1': 'PG_24V', '2': 'GND', '3': '+3V3', '4': None, '5': 'UV_SENSE', '6': '+3V3'}, FP['SOT236'])
R(P, '499k 1%', '24V_RAIL', 'UV_SENSE'); R(P, '10k 1%', 'UV_SENSE', 'GND'); R(P, '1M 1% (hyst)', 'PG_24V', 'UV_SENSE'); R(P, '10k', '+3V3', 'PG_24V')
for n in ('GND', '+3V3', '24V_RAIL', '24V_IN', '24V_F', '24V_BUCK', 'RTC_VDD'): PFLAG(P, n)
for n in ('+3V3', '24V_RAIL', 'GND', 'PG_3V3', 'PG_24V'): TPt(P, n)
y1 = P.bottom()

# ================= 2. SAFETY: KEEP-ALIVE, SFL, RAIL SWITCH =================
P = Placer(s, 20, y1 + 25, 20 + COLW, '2. Keep-alive (2 monostables), System Fault Latch, KA_KILL, Expansion pulses, back-to-back rail switch (C6 §1, §2)')
R(P, '100k (KA_ARM pull-down)', 'KA_ARM', 'GND')
for k, en in ((1, 'KA_EN1'), (2, 'KA_EN2')):
    u = s.ref('U')
    P.put(MS_, u, f'SN74LVC1G123DCTR (MS{k}, tW ~22ms)', {'1': 'GND', '2': 'KA_ARM', '3': 'KA_CLR', '5': en, '6': f'MS{k}_CX', '7': f'MS{k}_RCX'}, FP['SSOP8'], unit=1)
    P.put(MS_, u, 'SN74LVC1G123DCTR', {'4': 'GND', '8': '+3V3'}, FP['SSOP8'], unit=2)
    C(P, '220nF 25V X7R', f'MS{k}_CX', f'MS{k}_RCX'); R(P, '100k 1%', '+3V3', f'MS{k}_RCX'); C(P, '100nF', '+3V3', 'GND')
P.put(G11_, s.ref('U'), '74LVC1G11DBVR (KA_CLR = PG_24V & KA_KILL_N & SFL_OK)', {'1': 'PG_24V', '3': 'KA_KILL_N', '6': 'SFL_OK', '4': 'KA_CLR', '2': 'GND', '5': '+3V3'}, FP['SOT236'])
R(P, '100k (KA_KILL_N pull-down = killed until FW drives high)', 'KA_KILL_N', 'GND')
C(P, '100nF', '+3V3', 'GND')
P.put(FF74, s.ref('U'), '74LVC1G74DCUR (System Fault Latch)', {'2': 'GND', '1': 'GND', '7': 'SFL_PRE_N', '6': 'SFL_CLR_N', '5': 'SFL_OK', '3': None, '8': '+3V3', '4': 'GND'}, FP['VSSOP8'])
C(P, '100nF', '+3V3', 'GND')
R(P, '47k', 'KA_EN1', 'KA_DLY_RC'); C(P, '100nF (blanking 4.7ms)', 'KA_DLY_RC', 'GND')
P.put(G14_, s.ref('U'), '74LVC1G14DBVR', {'1': None, '2': 'KA_DLY_RC', '4': 'KA_DLY_N', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G32_, s.ref('U'), '74LVC1G32DBVR (TRIP_OK = FAULT_N | !KA_DLY)', {'1': 'OUT_FAULT_N', '2': 'KA_DLY_N', '4': 'TRIP_OK', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G08_, s.ref('U'), '74LVC1G08DBVR (SFL_CLR_N = TRIP_OK & PG_3V3)', {'1': 'TRIP_OK', '2': 'PG_3V3', '4': 'SFL_CLR_N', '3': 'GND', '5': '+3V3'}, FP['SOT235'])
P.put(G10_, s.ref('U'), 'SN74LVC1G10DBVR (SFL_PRE_N = !(FLT_REL & FAULT_N & PG_3V3))', {'1': 'FLT_REL_F', '3': 'OUT_FAULT_N', '6': 'PG_3V3', '4': 'SFL_PRE_N', '2': 'GND', '5': '+3V3'}, FP['SOT236'])
R(P, '100k (FLT_REL pull-down)', 'FLT_REL', 'GND'); R(P, '10k', 'FLT_REL', 'FLT_REL_F'); C(P, '100nF (glitch filter)', 'FLT_REL_F', 'GND')
u = s.ref('U')
P.put(G2G08_, u, 'SN74LVC2G08DCTR (KA_PULSE1 = KA_ARM & KA_EN1)', {'1': 'KA_ARM', '2': 'KA_EN1', '7': 'KA_PULSE1_R'}, FP['SSOP8'], unit=1)
P.put(G2G08_, u, 'SN74LVC2G08DCTR (KA_PULSE2 = KA_ARM & KA_EN2)', {'5': 'KA_ARM', '6': 'KA_EN2', '3': 'KA_PULSE2_R'}, FP['SSOP8'], unit=2)
P.put(G2G08_, u, 'SN74LVC2G08DCTR', {'4': 'GND', '8': '+3V3'}, FP['SSOP8'], unit=3)
R(P, '100R', 'KA_PULSE1_R', 'KA_PULSE1'); R(P, '100R', 'KA_PULSE2_R', 'KA_PULSE2')
q = s.ref('Q')
P.put(DPMOS_, q, 'DMPH6050SSD-13 (rail switch, back-to-back)', {'1': 'RAIL_S', '2': 'RAIL_G', '7': '24V_RAIL', '8': '24V_RAIL'}, FP['SO8'], {'LCSC': 'C5273044'}, unit=1)
P.put(DPMOS_, q, 'DMPH6050SSD-13', {'3': 'RAIL_S', '4': 'RAIL_G', '5': '24V_OUT_SW', '6': '24V_OUT_SW'}, FP['SO8'], unit=2)
R(P, '10k (gate pull-up, OFF default)', 'RAIL_S', 'RAIL_G'); DIO(P, DZ_, 'BZT52C12S', 'RAIL_S', 'RAIL_G', FP['SOD123'])
R(P, '10k', 'RAIL_G', 'RAIL_DRV')
P.put(NPN_, s.ref('Q'), 'MMBT3904', {'1': 'RAIL_B', '2': 'GND', '3': 'RAIL_DRV'}, FP['SOT23'])
R(P, '4.7k', 'KA_EN2', 'RAIL_B'); R(P, '100k', 'RAIL_B', 'GND')
C(P, '10uF 50V', '24V_OUT_SW', 'GND', FP['C12']); C(P, '100nF 50V', '24V_OUT_SW', 'GND', FP['C08'])
R(P, '100k', '24V_OUT_SW', 'RAIL_RB'); R(P, '15k', 'RAIL_RB', 'GND')
PFLAG(P, '24V_OUT_SW')
for n in ('KA_EN1', 'KA_EN2', 'SFL_OK', 'KA_CLR', '24V_OUT_SW', 'KA_ARM'): TPt(P, n)
y2 = P.bottom()

# ================= 3. OUTPUTS =================
P = Placer(s, 20, y2 + 25, 20 + COLW, '3. Outputs OUT1-4: AND gating, TPS4H160B (THER=HIGH), freewheel SS110, readback, IN_ANY (C6 §4, §6)')
P.put(Q08_, s.ref('U'), '74LVC08APW,118 (INx = OUTx_CMD & KA_EN1)', {'1': 'OUT1_CMD', '2': 'KA_EN1', '3': 'AND_OUT1', '4': 'OUT2_CMD', '5': 'KA_EN1', '6': 'AND_OUT2',
    '9': 'OUT3_CMD', '10': 'KA_EN1', '8': 'AND_OUT3', '12': 'OUT4_CMD', '13': 'KA_EN1', '11': 'AND_OUT4', '14': '+3V3', '7': 'GND'}, FP['TSSOP14'], {'LCSC': 'C6053'})
C(P, '100nF', '+3V3', 'GND')
for k in range(1, 5):
    R(P, '100k', f'OUT{k}_CMD', 'GND'); R(P, '4.7k (TI series R, SLVSCV8E)', f'AND_OUT{k}', f'DRV_IN{k}'); R(P, '100k', f'DRV_IN{k}', 'GND')
    DIO(P, D_, '1N4148WS', 'IN_ANY', f'AND_OUT{k}', FP['SOD323'])
R(P, '10k (beats TCA9555 100k pull-up)', 'IN_ANY', 'GND')
P.put(TPS4H, s.ref('U'), 'TPS4H160BQPWPRQ1', {'3': 'DRV_IN1', '4': 'DRV_IN2', '5': 'DRV_IN3', '6': 'DRV_IN4', '13': 'DRV_THER', '14': 'DRV_DIAG', '7': 'GND', '8': 'GND',
                                              '11': 'DRV_CL', '9': 'DRV_FLT', '10': 'DRV_CS', '20': '24V_OUT_SW', '21': '24V_OUT_SW', '22': '24V_OUT_SW', '23': '24V_OUT_SW',
                                              '27': 'OUT1', '28': 'OUT1', '25': 'OUT2', '26': 'OUT2', '17': 'OUT3', '18': 'OUT3', '15': 'OUT4', '16': 'OUT4',
                                              '1': 'GND', '12': 'GND', '29': 'GND', '2': None, '19': None, '24': None}, FP['HTSSOP28'], {'LCSC': 'C471053'})
R(P, '10k (THER=HIGH latch-off)', '+3V3', 'DRV_THER'); R(P, '10k (DIAG_EN high)', '+3V3', 'DRV_DIAG')
R(P, '1.2k 1% (R_CL -> 1.67A)', 'DRV_CL', 'GND'); R(P, '1k', 'DRV_CS', 'GND'); R(P, '4.7k (series)', 'DRV_FLT', 'OUT_FAULT_N'); R(P, '47k (pull-up)', '+3V3', 'OUT_FAULT_N')
for k in range(1, 5):
    DIO(P, DS_, 'SS110-LTP (freewheel)', f'OUT{k}', 'GND', FP['SMA'], LCSC='C85691')
    R(P, '100k', f'OUT{k}', f'OUT{k}_RB'); R(P, '15k', f'OUT{k}_RB', 'GND')
P.put(C06, s.ref('J'), 'J_OUT 24V coil outputs', {'1': 'OUT1', '2': 'OUT2', '3': 'OUT3', '4': 'OUT4', '5': 'GND', '6': 'GND'}, FP['T508_6'])
for n in ('OUT_FAULT_N', 'IN_ANY'): TPt(P, n)
y3 = P.bottom()

# ================= 4. MCU =================
X2 = 20 + COLW + 20
P = Placer(s, X2, 20, X2 + COLW, '4. ESP32-S3-WROOM-1-N8, USB-C service (no VBUS power path: S6), reset/boot, LEDs')
P.put(MCU_, s.ref('U'), 'ESP32-S3-WROOM-1-N8', {
    '1': 'GND', '40': 'GND', '41': 'GND', '2': '+3V3', '3': 'ESP_EN',
    '4': 'OUT1_CMD', '5': 'OUT2_CMD', '6': 'OUT3_CMD', '7': 'OUT4_CMD', '8': 'RB_RX', '9': 'RB_DE', '10': 'FA_TX', '11': 'FA_RX',
    '12': 'I2C_SDA', '13': 'USB_DN', '14': 'USB_DP', '15': 'GPIO3_STRAP', '16': None, '17': 'I2C_SCL', '18': 'IOX_INT_N', '19': 'KA_ARM',
    '20': 'WATER1', '21': 'WATER2', '22': 'RB_TX', '23': 'FA_DE', '24': 'EXP_DETECT_N', '25': 'STATUS_LED', '26': None, '27': 'BOOT_N',
    '28': 'FLT_REL', '29': 'IO36_SPARE', '30': 'KA_KILL_N', '31': 'FB_TX', '32': 'FB_RX', '33': 'FB_DE', '34': 'IR_TX', '35': 'IR_RX',
    '36': 'U0RXD', '37': 'U0TXD', '38': 'OUT_FAULT_N', '39': 'V24_SENSE'}, FP['ESP'], {'LCSC': 'C2913198'})
C(P, '10uF', '+3V3', 'GND', FP['C08']); C(P, '100nF', '+3V3', 'GND')
R(P, '10k (GPIO3 strap high)', '+3V3', 'GPIO3_STRAP'); R(P, '10k', '+3V3', 'ESP_EN'); C(P, '1uF', 'ESP_EN', 'GND'); P.put(SW_, s.ref('SW'), 'RESET', {'1': 'ESP_EN', '2': 'GND'}, FP['SW'])
R(P, '10k', '+3V3', 'BOOT_N'); P.put(SW_, s.ref('SW'), 'BOOT/SET (GPIO0)', {'1': 'BOOT_N', '2': 'GND'}, FP['SW'])
R(P, '1k', 'STATUS_LED', 'LED_ST_A'); P.put(LED_, s.ref('D'), 'LED status', {'1': 'GND', '2': 'LED_ST_A'}, FP['LED'])
R(P, '2.2k', '+3V3', 'LED_PW_A'); P.put(LED_, s.ref('D'), 'LED 3V3', {'1': 'GND', '2': 'LED_PW_A'}, FP['LED'])
P.put(USBC_, s.ref('J'), 'USB-C service (USB4105-GF-A)', {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'A4': 'USB_VBUS', 'A9': 'USB_VBUS', 'B4': 'USB_VBUS', 'B9': 'USB_VBUS',
                                                         'A5': 'USB_CC1', 'B5': 'USB_CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DN', 'B7': 'USB_DN', 'A8': None, 'B8': None, 'SH': 'GND'}, FP['USBC'], {'LCSC': 'C3025063'})
R(P, '5.1k', 'USB_CC1', 'GND'); R(P, '5.1k', 'USB_CC2', 'GND'); R(P, '100k (VBUS bleed, not a supply)', 'USB_VBUS', 'GND')
P.put(ESD_, s.ref('U'), 'USBLC6-2SC6', {'1': 'USB_DP', '6': 'USB_DP', '3': 'USB_DN', '4': 'USB_DN', '2': 'GND', '5': '+3V3'}, FP['SOT236'])
for n in ('U0RXD', 'U0TXD', 'IO36_SPARE', 'ESP_EN', 'BOOT_N'): TPt(P, n)
y4 = P.bottom()

# ================= 5. IO: expander, RTC, inputs =================
P = Placer(s, X2, y4 + 25, X2 + COLW, '5. TCA9555 (0x24), RTC PCF85063A (0x51), keycard + 4 DI, 2 water pulse, service button (C6 §9)')
P.put(IOX_, s.ref('U'), 'TCA9555PWR (addr 0x24)', {'1': 'IOX_INT_N', '22': 'I2C_SCL', '23': 'I2C_SDA', '24': '+3V3', '12': 'GND', '3': '+3V3', '2': 'GND', '21': 'GND',
                                                 '4': 'KEYCARD_IN', '5': 'DI1_IN', '6': 'DI2_IN', '7': 'DI3_IN', '8': 'DI4_IN', '9': 'SVC_BTN', '10': 'IN_ANY', '11': 'RAIL_RB',
                                                 '13': 'OUT1_RB', '14': 'OUT2_RB', '15': 'OUT3_RB', '16': 'OUT4_RB', '17': 'KA_EN1', '18': 'KA_EN2', '19': 'PG_24V', '20': 'SFL_OK'}, FP['TSSOP24'], {'LCSC': 'C465732'})
C(P, '100nF', '+3V3', 'GND')
R(P, '4.7k', '+3V3', 'I2C_SDA'); R(P, '4.7k', '+3V3', 'I2C_SCL'); R(P, '10k', '+3V3', 'IOX_INT_N')
P.put(RTC, s.ref('U'), 'PCF85063ATT (0x51) ' + V, {'1': 'RTC_XI', '2': 'RTC_XO', '8': 'RTC_VDD', '4': 'GND', '6': 'I2C_SCL', '5': 'I2C_SDA', '3': None, '7': None}, FP['TSSOP8'])
P.put(XTAL_, s.ref('Y'), 'CJK08-327680720B20 32.768kHz 7pF', {'1': 'RTC_XI', '2': 'RTC_XO'}, FP['XTAL'])
R(P, '1k (supercap charge)', '+3V3', 'RTC_CHG'); DIO(P, DS_, 'BAT54WS', 'RTC_VDD', 'RTC_CHG', FP['SOD323'])
p_sc = P.put(CP_, s.ref('C'), '0.22F 5.5V supercap (DNP EVT, see A2 §5)', {'1': 'RTC_VDD', '2': 'GND'}, FP['SCAP'], dnp=True); C(P, '100nF', 'RTC_VDD', 'GND')
for nm in ('KEYCARD', 'DI1', 'DI2', 'DI3', 'DI4'):
    R(P, '10k (24V-tolerant series)', f'{nm}_T', f'{nm}_IN'); R(P, '10k', '+3V3', f'{nm}_IN')
    DIO(P, DS_, 'BAT54WS (clamp)', '+3V3', f'{nm}_IN', FP['SOD323'])
    C(P, '100nF', f'{nm}_IN', 'GND')
P.put(C06, s.ref('J'), 'J_DI keycard + wall DI (dry contact)', {'1': 'KEYCARD_T', '2': 'DI1_T', '3': 'DI2_T', '4': 'DI3_T', '5': 'DI4_T', '6': 'GND'}, FP['T508_6'])
for nm in ('WATER1', 'WATER2'):
    R(P, '10k', f'{nm}_T', nm); R(P, '10k', '+3V3', nm); DIO(P, DS_, 'BAT54WS (clamp)', '+3V3', nm, FP['SOD323']); C(P, '100nF', nm, 'GND')
P.put(C03, s.ref('J'), 'J_PULSE water meters', {'1': 'WATER1_T', '2': 'WATER2_T', '3': 'GND'}, FP['T381_3'])
R(P, '10k', '+3V3', 'SVC_BTN'); P.put(SW_, s.ref('SW'), 'SERVICE (fault reset, hold 2s)', {'1': 'SVC_BTN', '2': 'GND'}, FP['SW'])
y5 = P.bottom()

# ================= 6. RS-485 #1 RoomBus master + eFuse =================
X3 = X2 + COLW + 20
P = Placer(s, X3, 20, X3 + COLW, '6. RS-485 #1 CNX RoomBus V1 master, bus 24 V via TPS26600 eFuse (RB-04 approved)')
P.put(RS485_, s.ref('U'), 'THVD2410DR', {'1': 'RB_RX', '2': 'GND', '3': 'RB_DE', '4': 'RB_TX', '5': 'GND', '6': 'RB_A', '7': 'RB_B', '8': '+3V3'}, FP['VSON8'], {'LCSC': 'C1849398'})
C(P, '100nF', '+3V3', 'GND'); R(P, '10k', 'RB_DE', 'GND')
TVSb(P, 'SMAJ30CA', 'RB_A', 'GND', FP['SMA']); TVSb(P, 'SMAJ30CA', 'RB_B', 'GND', FP['SMA'])
P.put(DIP4_, s.ref('SW'), 'RB TERM120/TERM600/BIAS_A/BIAS_B (RCU end: 1,3,4 ON)', {'1': 'RB_A', '8': 'RB_T120', '2': 'RB_A', '7': 'RB_T600', '3': 'RB_A', '6': 'RB_BA', '4': 'RB_B', '5': 'RB_BB'}, FP['DIP4'])
R(P, '120R 0805', 'RB_T120', 'RB_B', FP['R08']); R(P, '604R 1% 0805', 'RB_T600', 'RB_B', FP['R08'])
R(P, '560R', '+3V3', 'RB_BA'); R(P, '560R', 'RB_BB', 'GND')
P.put(EFUSE, s.ref('U'), 'TPS26600PWPR (I_LIM 1.2A, auto-retry)', {'1': '24V_RAIL', '2': '24V_RAIL', '3': 'GND', '5': 'GND', '6': 'GND', '7': 'PG_24V', '8': 'GND', '9': 'GND',
                                                                 '15': '24V_RB', '16': '24V_RB', '14': 'RB_PWR_FLT', '10': None, '11': 'RB_ILIM', '12': 'RB_DVDT', '17': 'GND', '4': None, '13': None}, FP['HTSSOP16'], {'LCSC': 'C544399'})
C(P, '1uF 50V', '24V_RAIL', 'GND', FP['C08']); R(P, '10k 1% (12k/R -> 1.2A)', 'RB_ILIM', 'GND'); C(P, '22nF', 'RB_DVDT', 'GND')
R(P, '100k', '+3V3', 'RB_PWR_FLT'); C(P, '10uF 50V', '24V_RB', 'GND', FP['C12']); DIO(P, DZ_, 'SMBJ33A', '24V_RB', 'GND', FP['SMB'])
P.put(C04, s.ref('J'), 'J_RB1 RoomBus (1 +24V, 2 0V, 3 A, 4 B)', {'1': '24V_RB', '2': 'GND', '3': 'RB_A', '4': 'RB_B'}, FP['P508_4'])
P.put(C04, s.ref('J'), 'J_RB2 RoomBus daisy-chain (same pinout)', {'1': '24V_RB', '2': 'GND', '3': 'RB_A', '4': 'RB_B'}, FP['P508_4'])
for n in ('RB_A', 'RB_B', 'RB_DE', 'RB_PWR_FLT', '24V_RB'): TPt(P, n)
y6 = P.bottom()

# ================= 7. RS-485 #2 Field A / Building Bus =================
P = Placer(s, X3, y6 + 25, X3 + COLW, '7. RS-485 #2 Field A master / Building Bus Modbus slave (BB Rev B §13-15): series protection, TERM 100/120, bias, J_BUS + J_AUX')
P.put(RS485_, s.ref('U'), 'THVD2410DR', {'1': 'FA_RX', '2': 'GND', '3': 'FA_DE', '4': 'FA_TX', '5': 'GND', '6': 'FA_A', '7': 'FA_B', '8': '+3V3'}, FP['VSON8'], {'LCSC': 'C1849398'})
C(P, '100nF', '+3V3', 'GND'); R(P, '10k', 'FA_DE', 'GND')
P.put(PTC_, s.ref('F'), 'Series protection A: PTC/low-R/TBU TBD, R<=5R ' + V, {'1': 'FA_A_T', '2': 'FA_A'}, FP['F1206'])
P.put(PTC_, s.ref('F'), 'Series protection B: PTC/low-R/TBU TBD, R<=5R ' + V, {'1': 'FA_B_T', '2': 'FA_B'}, FP['F1206'])
TVSb(P, 'SMAJ30CA', 'FA_A', 'GND', FP['SMA']); TVSb(P, 'SMAJ30CA', 'FA_B', 'GND', FP['SMA'])
P.put(DIP4_, s.ref('SW'), 'FA TERM120/TERM600(=100 with 120)/BIAS_A/BIAS_B, default all OFF', {'1': 'FA_A', '8': 'FA_T120', '2': 'FA_A', '7': 'FA_T600', '3': 'FA_A', '6': 'FA_BA', '4': 'FA_B', '5': 'FA_BB'}, FP['DIP4'])
R(P, '120R 0805', 'FA_T120', 'FA_B', FP['R08']); R(P, '604R 1% 0805', 'FA_T600', 'FA_B', FP['R08'])
R(P, '560R', '+3V3', 'FA_BA'); R(P, '560R', 'FA_BB', 'GND')
P.put(C04, s.ref('J'), 'J_BUS2A 3.81mm (A, B, COM, SHLD) NOT ETHERNET / NO PoE', {'1': 'FA_A_T', '2': 'FA_B_T', '3': 'GND', '4': 'SHLD2'}, FP['P381_4'])
P.put(C04, s.ref('J'), 'J_BUS2B 3.81mm daisy-chain', {'1': 'FA_A_T', '2': 'FA_B_T', '3': 'GND', '4': 'SHLD2'}, FP['P381_4'])
P.put(PTC_, s.ref('F'), 'PTC 0.2A hold (field 24V)', {'1': '24V_RAIL', '2': '24V_FIELD_P'}, FP['F1206'])
DIO(P, DS_, 'SS110 (no back-feed from field)', '24V_FIELD', '24V_FIELD_P', FP['SMA'])
P.put(C02, s.ref('J'), 'J_AUX2 5.08mm (24V_FIELD, 0V) do not connect to Building Bus', {'1': '24V_FIELD', '2': 'GND'}, FP['P508_2'])
PFLAG(P, '24V_FIELD')
for n in ('FA_A', 'FA_B', 'FA_DE'): TPt(P, n)
y7 = P.bottom()

# ================= 8. J_EXP =================
P = Placer(s, X3, y7 + 25, X3 + COLW, '8. J_EXP 2x9 to Expansion (C6 §3.2): pulses, no coil current')
P.put(C2x9, s.ref('J'), 'J_EXP 2x9 2.54mm', {'1': 'GND', '2': 'KA_PULSE2', '3': 'GND', '4': 'GND', '5': '+3V3', '6': 'GND', '7': 'I2C_SDA', '8': 'I2C_SCL', '9': 'KA_PULSE1',
                                              '10': 'OUT_FAULT_N', '11': 'IOX_INT_N', '12': 'FB_TX', '13': 'FB_RX', '14': 'FB_DE', '15': 'IR_TX', '16': 'IR_RX', '17': 'EXP_DETECT_N', '18': 'GND'}, FP['HDR2x9'])
R(P, '10k', '+3V3', 'EXP_DETECT_N'); R(P, '10k (FB_DE pull-down)', 'FB_DE', 'GND'); R(P, '100k', 'IR_RX', '+3V3'); R(P, '100k', 'FB_RX', '+3V3')
y8 = P.bottom()

s.write(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'svc_core.kicad_sch'), comments=(
    'Generated from docs/svc100_din_r8/schematic/gen/core.py - edit the generator, not the file',
    'Design basis: R8_SCH_CORRECTIONS_C6.md + R8_BUILDING_BUS_PHY_REVIEW.md Rev B',
    'PCB fabrication NO-GO / Energizing NO-GO / No production tag',
    '[VERIFY] items are open schematic-review items', ))
print('parts', len(s.parts), 'pins', len(s.intended), 'bottoms', round(y3), round(y5), round(y8))
