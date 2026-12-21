"""Shared symbol definitions, footprints and helpers for the R8 Core and Expansion generators."""
import sys, json
sys.path.insert(0, '' + __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '')
from schgen import *
class _H: s = None
H = _H()


# ---------------- symbol definitions ----------------
R_ = libsym('Device', 'R'); C_ = libsym('Device', 'C'); CP_ = libsym('Device', 'C_Polarized'); L_ = libsym('Device', 'L')
D_ = libsym('Device', 'D'); DS_ = libsym('Device', 'D_Schottky'); DZ_ = libsym('Device', 'D_Zener'); TVS_ = libsym('Device', 'D_TVS')
LED_ = libsym('Device', 'LED'); FUSE_ = libsym('Device', 'Fuse'); PTC_ = libsym('Device', 'Polyfuse'); XTAL_ = libsym('Device', 'Crystal')
SW_ = libsym('Switch', 'SW_Push'); DIP4_ = libsym('Switch', 'SW_DIP_x04'); TP_ = libsym('Connector', 'TestPoint')
PF_ = libsym('power', 'PWR_FLAG')
C02 = libsym('Connector_Generic', 'Conn_01x02'); C03 = libsym('Connector_Generic', 'Conn_01x03'); C04 = libsym('Connector_Generic', 'Conn_01x04')
C06 = libsym('Connector_Generic', 'Conn_01x06'); C2x9 = libsym('Connector_Generic', 'Conn_02x09_Odd_Even')
NPN_ = libsym('Transistor_BJT', 'MMBT3904'); DPMOS_ = libsym('Transistor_FET', 'DMP6050SSD')
MS_ = libsym('74xGxx', '74LVC1G123'); G08_ = libsym('74xGxx', '74LVC1G08'); G00_ = libsym('74xGxx', '74LVC1G00')
G32_ = libsym('74xGxx', '74LVC1G32'); G14_ = libsym('74xGxx', '74LVC1G14'); G11_ = libsym('74xGxx', '74LVC1G11'); G2G08_ = libsym('74xGxx', '74LVC2G08'); G10_ = libsym('74xGxx', '74LVC1G10')
RS485_ = boxsym('THVD2410DR', left=[('8', 'VCC', 'power_in'), ('4', 'D', 'input'), ('3', 'DE', 'input'), ('2', '~{RE}', 'input'), ('1', 'R', 'output'), ('5', 'GND', 'power_in')], right=[('6', 'A', 'bidirectional'), ('7', 'B', 'bidirectional')]);
Q08_ = boxsym('74LVC08APW', left=[('1', '1A', 'input'), ('2', '1B', 'input'), ('4', '2A', 'input'), ('5', '2B', 'input'), ('9', '3A', 'input'), ('10', '3B', 'input'), ('12', '4A', 'input'), ('13', '4B', 'input')], right=[('3', '1Y', 'output'), ('6', '2Y', 'output'), ('8', '3Y', 'output'), ('11', '4Y', 'output'), ('14', 'VCC', 'power_in'), ('7', 'GND', 'power_in')]); IOX_ = libsym('Interface_Expansion', 'TCA9555PWR')
MCU_ = libsym('RF_Module', 'ESP32-S3-WROOM-1'); USBC_ = libsym('Connector', 'USB_C_Receptacle_USB2.0_16P'); ESD_ = libsym('Power_Protection', 'USBLC6-2SC6')
SUP_ = libsym('Power_Supervisor', 'TPS3808DBV')

TPS4H = boxsym('TPS4H160B', left=[('3', 'IN1', 'input'), ('4', 'IN2', 'input'), ('5', 'IN3', 'input'), ('6', 'IN4', 'input'), None,
                                   ('13', 'THER', 'input'), ('14', 'DIAG_EN', 'input'), ('7', 'SEH', 'input'), ('8', 'SEL', 'input'), ('11', 'CL', 'passive'),
                                   ('9', 'FAULT', 'open_collector'), ('10', 'CS', 'output')],
               right=[('20', 'VS', 'power_in'), ('21', 'VS', 'power_in'), ('22', 'VS', 'power_in'), ('23', 'VS', 'power_in'), None,
                      ('27', 'OUT1', 'output'), ('28', 'OUT1', 'passive'), ('25', 'OUT2', 'output'), ('26', 'OUT2', 'passive'),
                      ('17', 'OUT3', 'output'), ('18', 'OUT3', 'passive'), ('15', 'OUT4', 'output'), ('16', 'OUT4', 'passive')],
               bottom=[('1', 'GND', 'power_in'), ('12', 'GND', 'power_in'), ('29', 'EP', 'passive'), ('2', 'NC', 'no_connect'), ('19', 'NC', 'no_connect'), ('24', 'NC', 'no_connect')])
LMR = boxsym('LMR51610', left=[('5', 'VIN', 'power_in'), ('4', 'EN', 'input'), ('2', 'GND', 'power_in')], right=[('1', 'CB', 'passive'), ('6', 'SW', 'output'), ('3', 'FB', 'input')])
TLV803 = boxsym('TLV803S', left=[('3', 'VDD', 'power_in'), ('1', 'GND', 'power_in')], right=[('2', '~{RESET}', 'open_collector')])
FF74 = boxsym('74LVC1G74', left=[('2', 'D', 'input'), ('1', 'CLK', 'input'), ('7', '~{PRE}', 'input'), ('6', '~{CLR}', 'input')],
              right=[('5', 'Q', 'output'), ('3', '~{Q}', 'output'), ('8', 'VCC', 'power_in'), ('4', 'GND', 'power_in')])
EFUSE = libsym('Power_Management', 'TPS26600PWP')
RTC = boxsym('PCF85063ATT', left=[('1', 'OSCI', 'input'), ('2', 'OSCO', 'output'), ('8', 'VDD', 'power_in'), ('4', 'VSS', 'power_in')],
             right=[('6', 'SCL', 'input'), ('5', 'SDA', 'bidirectional'), ('3', '~{INT}', 'open_collector'), ('7', 'CLKOUT', 'output')])

FP = dict(R='Resistor_SMD:R_0603_1608Metric', R08='Resistor_SMD:R_0805_2012Metric', C='Capacitor_SMD:C_0603_1608Metric',
          C08='Capacitor_SMD:C_0805_2012Metric', C12='Capacitor_SMD:C_1206_3216Metric', SMA='Diode_SMD:D_SMA', SMB='Diode_SMD:D_SMB',
          SOD323='Diode_SMD:D_SOD-323', SOD123='Diode_SMD:D_SOD-323', LED='LED_SMD:LED_0603_1608Metric', SOT23='Package_TO_SOT_SMD:SOT-23',
          SOT235='Package_TO_SOT_SMD:SOT-23-5', SOT236='Package_TO_SOT_SMD:SOT-23-6', VSSOP8='Package_SO:VSSOP-8_2.3x2mm_P0.5mm',
          SO8='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', TSSOP14='Package_SO:TSSOP-14_4.4x5mm_P0.65mm', TSSOP24='Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm',
          TSSOP8='Package_SO:TSSOP-8_3x3mm_P0.65mm', HTSSOP28='Package_SO:HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP2.85x5.4mm',
          HTSSOP16='Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm', VSON8='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', SSOP8='Package_SO:SSOP-8_2.95x2.8mm_P0.65mm', L6045='Inductor_SMD:L_Changjiang_FNR6045S', XTAL2012='Crystal:Crystal_SMD_2012-2Pin_2.0x1.2mm',
          T508_2='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal',
          T508_4='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-4-5.08_1x04_P5.08mm_Horizontal',
          T508_6='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-6-5.08_1x06_P5.08mm_Horizontal',
          T381_3='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MPT-0,5-3-2.54_1x03_P2.54mm_Horizontal',
          P381_4='Connector_Phoenix_MC:PhoenixContact_MC_1,5_4-G-3.81_1x04_P3.81mm_Horizontal',
          P508_2='Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal',
          P508_4='Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_4-G-5,08_1x04_P5.08mm_Horizontal',
          HDR2x9='Connector_PinHeader_2.54mm:PinHeader_2x09_P2.54mm_Vertical', TP='TestPoint:TestPoint_Pad_D1.5mm',
          SW='Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A', DIP4='Button_Switch_SMD:SW_DIP_SPSTx04_Slide_6.7x11.72mm_W8.61mm_P2.54mm_LowProfile',
          USBC='Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal', ESP='RF_Module:ESP32-S3-WROOM-1',
          XTAL='Crystal:Crystal_SMD_2012-2Pin_2.0x1.2mm', F1812='Fuse:Fuse_1206_3216Metric', F1206='Fuse:Fuse_1206_3216Metric',
          L='Inductor_SMD:L_Changjiang_FNR6045S', CPEL='Capacitor_SMD:CP_Elec_10x10', SCAP='Capacitor_THT:CP_Radial_D6.3mm_P2.50mm')

V = '[VERIFY]'
def R(p, val, a, b, fp=FP['R'], **f): return p.put(R_, H.s.ref('R'), val, {'1': a, '2': b}, fp, f or None)
def C(p, val, a, b, fp=FP['C'], **f): return p.put(C_, H.s.ref('C'), val, {'1': a, '2': b}, fp, f or None)
def CP(p, val, pos, neg, fp=FP['CPEL'], **f): return p.put(CP_, H.s.ref('C'), val, {'1': pos, '2': neg}, fp, f or None)
def DIO(p, sd, val, k, a, fp, **f): return p.put(sd, H.s.ref('D'), val, {'1': k, '2': a}, fp, f or None)
def TVSb(p, val, a1, a2, fp, **f): return p.put(TVS_, H.s.ref('D'), val, {'1': a1, '2': a2}, fp, f or None)
def TPt(p, net): return p.put(TP_, H.s.ref('TP'), net, {'1': net}, FP['TP'])
def PFLAG(p, net): return p.put(PF_, H.s.ref('#FLG'), 'PWR_FLAG', {'1': net}, '')


CNX_TCA6416A = boxsym('TCA6416APWR', left=[('2', 'VCCI', 'power_in'), ('24', 'VCCP', 'power_in'), ('3', '~{RESET}', 'input'), ('22', 'SCL', 'input'), ('23', 'SDA', 'bidirectional'), ('21', 'ADDR', 'input'), ('1', '~{INT}', 'open_collector'), ('12', 'GND', 'power_in')],
    right=[('4', 'P00', 'bidirectional'), ('5', 'P01', 'bidirectional'), ('6', 'P02', 'bidirectional'), ('7', 'P03', 'bidirectional'), ('8', 'P04', 'bidirectional'), ('9', 'P05', 'bidirectional'), ('10', 'P06', 'bidirectional'), ('11', 'P07', 'bidirectional'),
           ('13', 'P10', 'bidirectional'), ('14', 'P11', 'bidirectional'), ('15', 'P12', 'bidirectional'), ('16', 'P13', 'bidirectional'), ('17', 'P14', 'bidirectional'), ('18', 'P15', 'bidirectional'), ('19', 'P16', 'bidirectional'), ('20', 'P17', 'bidirectional')])
NMOS_ = libsym('Transistor_FET', '2N7002')
