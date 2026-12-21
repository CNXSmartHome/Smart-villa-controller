"""SVC Family R8 — A8 candidate PCB B: CPU / Communication / HMI (top board of the 6M dual-stack common platform). Generated.
ESP32-S3 module, USB-C service, reset/boot/service buttons, LEDs, RTC, three THVD2410 transceivers (Field B = SVC-200 only).
+3V3 comes from PCB A through the B2B header; CPU_PRES1_N/2_N are tied to GND here (D-02: present = LOW on PCB A, any loss = HIGH)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a8_common import *
s = Sheet('SVC Family R8 PCB B - CPU / Communication / HMI (common platform SVC-100 / SVC-200)', 'R8-SCH-C6-A8', 'CNX Smart Solutions Co., Ltd.', paper='A1', project='svc_cpu')
H.s = s
COLW = 380

P = Placer(s, 20, 20, 20 + COLW, '1. ESP32-S3-WROOM-1-N8 (A3 pin map; GPIO pin 24 -> OUT5_CMD, pin 29 -> OUT6_CMD), USB-C service, reset/boot, LEDs')
P.put(MCU_, s.ref('U'), 'ESP32-S3-WROOM-1-N8', {
    '1': 'GND', '40': 'GND', '41': 'GND', '2': '+3V3', '3': 'ESP_EN',
    '4': 'OUT1_CMD', '5': 'OUT2_CMD', '6': 'OUT3_CMD', '7': 'OUT4_CMD', '8': 'RB_RX', '9': 'RB_DE', '10': 'FA_TX', '11': 'FA_RX',
    '12': 'I2C_SDA', '13': 'USB_DN', '14': 'USB_DP', '15': 'GPIO3_STRAP', '16': None, '17': 'I2C_SCL', '18': 'IOX_INT_N', '19': 'KA_ARM',
    '20': 'WATER1', '21': 'WATER2', '22': 'RB_TX', '23': 'FA_DE', '24': 'OUT5_CMD', '25': 'STATUS_LED', '26': None, '27': 'BOOT_N',
    '28': 'FLT_REL', '29': 'OUT6_CMD', '30': 'KA_KILL_N', '31': 'FB_TX', '32': 'FB_RX', '33': 'FB_DE', '34': 'IR_TX', '35': 'IR_RX',
    '36': 'U0RXD', '37': 'U0TXD', '38': 'OUT_FAULT_N', '39': 'V24_SENSE'}, FP['ESP'], {'LCSC': 'C2913198'})
C(P, '10uF', '+3V3', 'GND', FP['C08']); C(P, '100nF', '+3V3', 'GND')
R(P, '10k (GPIO3 strap high)', '+3V3', 'GPIO3_STRAP'); R(P, '10k', '+3V3', 'ESP_EN'); C(P, '1uF', 'ESP_EN', 'GND'); P.put(SW_, s.ref('SW'), 'RESET', {'1': 'ESP_EN', '2': 'GND'}, FP['SW'])
R(P, '10k', '+3V3', 'BOOT_N'); P.put(SW_, s.ref('SW'), 'BOOT/SET (GPIO0)', {'1': 'BOOT_N', '2': 'GND'}, FP['SW'])
P.put(SW_, s.ref('SW'), 'SERVICE (fault reset, hold 2s; pull-up on PCB A)', {'1': 'SVC_BTN', '2': 'GND'}, FP['SW'])
R(P, '1k', 'STATUS_LED', 'LED_ST_A'); P.put(LED_, s.ref('D'), 'LED status', {'1': 'GND', '2': 'LED_ST_A'}, FP['LED'])
R(P, '2.2k', '+3V3', 'LED_PW_A'); P.put(LED_, s.ref('D'), 'LED 3V3', {'1': 'GND', '2': 'LED_PW_A'}, FP['LED'])
P.put(USBC_, s.ref('J'), 'USB-C service (USB4105-GF-A)', {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'A4': 'USB_VBUS', 'A9': 'USB_VBUS', 'B4': 'USB_VBUS', 'B9': 'USB_VBUS',
                                                         'A5': 'USB_CC1', 'B5': 'USB_CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DN', 'B7': 'USB_DN', 'A8': None, 'B8': None, 'SH': 'GND'}, FP['USBC'], {'LCSC': 'C3025063'})
R(P, '5.1k', 'USB_CC1', 'GND'); R(P, '5.1k', 'USB_CC2', 'GND'); R(P, '100k (VBUS bleed, not a supply: no VBUS path to +3V3)', 'USB_VBUS', 'GND')
P.put(ESD_, s.ref('U'), 'USBLC6-2SC6', {'1': 'USB_DP', '6': 'USB_DP', '3': 'USB_DN', '4': 'USB_DN', '2': 'GND', '5': '+3V3'}, FP['SOT236'])
for n in ('U0RXD', 'U0TXD', 'ESP_EN', 'BOOT_N'): TPt(P, n)
y1 = P.bottom()

P = Placer(s, 20, y1 + 25, 20 + COLW, '2. RTC PCF85063A (0x51), crystal 7 pF, supercap DNP (RTC-1 open)')
P.put(RTC, s.ref('U'), 'PCF85063ATT (0x51)', {'1': 'RTC_XI', '2': 'RTC_XO', '8': 'RTC_VDD', '4': 'GND', '6': 'I2C_SCL', '5': 'I2C_SDA', '3': None, '7': None}, FP['TSSOP8'])
P.put(XTAL_, s.ref('Y'), 'CJK08-327680720B20 32.768kHz 7pF', {'1': 'RTC_XI', '2': 'RTC_XO'}, FP['XTAL'])
R(P, '1k (supercap charge)', '+3V3', 'RTC_CHG'); DIO(P, DS_, 'BAT54WS', 'RTC_VDD', 'RTC_CHG', FP['SOD323'])
P.put(CP_, s.ref('C'), '0.22F 5.5V supercap (DNP EVT, see A2 §5)', {'1': 'RTC_VDD', '2': 'GND'}, FP['SCAP'], dnp=True); C(P, '100nF', 'RTC_VDD', 'GND')
PFLAG(P, 'RTC_VDD')
y2 = P.bottom()

X2 = 20 + COLW + 20
P = Placer(s, X2, 20, X2 + COLW, '3. RS-485 transceivers + termination/bias DIP (line protection and terminals on PCB A): #1 RoomBus, #2 Field A, #3 Field B (SVC-200)')
for bus, var in (('RB', {}), ('FA', {}), ('FB', V200)):
    P.put(RS485_, s.ref('U'), 'THVD2410DR', {'1': f'{bus}_RX', '2': 'GND', '3': f'{bus}_DE', '4': f'{bus}_TX', '5': 'GND', '6': f'{bus}_A', '7': f'{bus}_B', '8': '+3V3'}, FP['VSON8'], dict(LCSC='C1849398', **var))
    C(P, '100nF', '+3V3', 'GND', **var); R(P, '10k (DE pull-down)', f'{bus}_DE', 'GND')
R(P, '100k (FB_RX idle high, populated both)', '+3V3', 'FB_RX')
# A5 LC-1: termination / bias DIP switches moved from PCB A (not reachable under PCB B) to PCB B front
for bus, txt, var in (('RB', 'RCU end: 1,3,4 ON', {}), ('FA', 'default all OFF', {}), ('FB', 'default all OFF', V200)):
    P.put(DIP4_, s.ref('SW'), f'{bus} TERM120/TERM600/BIAS_A/BIAS_B ({txt}) - front accessible', {'1': f'{bus}_A', '8': f'{bus}_T120', '2': f'{bus}_A', '7': f'{bus}_T600', '3': f'{bus}_A', '6': f'{bus}_BA', '4': f'{bus}_B', '5': f'{bus}_BB'}, FP['DIP4'], dict(var))
    R(P, '120R 0805', f'{bus}_T120', f'{bus}_B', FP['R08'], **var); R(P, '604R 1% 0805', f'{bus}_T600', f'{bus}_B', FP['R08'], **var)
    R(P, '560R 0805 (bias; power rating vs miswire = ECO-9R open)', '+3V3', f'{bus}_BA', FP['R08'], **var); R(P, '560R 0805 (bias)', f'{bus}_BB', 'GND', FP['R08'], **var)
R(P, '100k (IR_RX idle high)', '+3V3', 'IR_RX')
y3 = P.bottom()

P = Placer(s, X2, y3 + 25, X2 + COLW, '4. B2B header to PCB A (2x36 guarded, GSENSE Kelvin tap); CPU_PRES1_N/2_N tied to PCB B GND at both connector ends')
nets = b2b_nets()
P.put(C2x36, s.ref('J'), 'J_B2B header 2x36 2.54mm gold, 2.5mm body (PCB B; mated board gap ~11.0 mm, B2B-1)', nets, FP['B2B_B'])
R(P, '0R (GSENSE: Kelvin tap of PCB B GND plane at the ESP32 module, no load current)', 'GSENSE', 'GND')
R(P, '0R (CPU_PRES1_N to PCB B GND, end 1)', 'CPU_PRES1_N', 'GND'); R(P, '0R (CPU_PRES2_N to PCB B GND, end 2)', 'CPU_PRES2_N', 'GND')
for n in ('+3V3', 'GND'): PFLAG(P, n)
y4 = P.bottom()

s.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'svc_cpu.kicad_sch'), comments=(
    'Generated from hardware/kicad/r8_claude/gen/a8_cpu.py - edit the generator, not the file',
    'A6 candidate common platform PCB B. Field Variant = SVC-200 only for the Field B transceiver',
    'PCB fabrication NO-GO / Energizing NO-GO / No production tag', ''))
print('PCB B parts', len(s.parts), 'pins', len(s.intended))
