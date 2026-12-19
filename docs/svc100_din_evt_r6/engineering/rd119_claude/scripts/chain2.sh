#!/bin/bash
# RD-122/123 block 3 (SPI/LAN first, then remaining signals); P0 nets are hard
export NEG_LAYS=F.Cu,In2.Cu,B.Cu NEG_HW=0.9 NEG_CAP=4000000
F=+5V,+5V_PSU,RLY_5V,RLY_INH_A,GATE3,ARM_Q,PSU_SENSE,PSU_OK,COIL2,VBUS,EN,RLY_INH,COIL3,GATE2,DI4_S,COIL4
NEG_FIXED=$F python3 -u ../pipe/closer.py r6l/S9.kicad_pcb r6l/T1.kicad_pcb --nets ETH_SCLK,ETH_MOSI,ETH_MISO,ETH_CS,ETH_RST,ETH_INT,LAN_3V3,LAN_CT --margins 6,14 --maxrip 10 --soft 0.15
S=ETH_SCLK,ETH_MOSI,ETH_MISO,ETH_CS,ETH_RST,ETH_INT,LAN_3V3,LAN_CT
NEG_FIXED=$F,$S python3 -u ../pipe/closer.py r6l/T1.kicad_pcb r6l/T2.kicad_pcb --nets U0RXD,U0TXD,DTR,RTS,IO0,SDA,DI1,DI3,DI4,LED_STAT,BTN_SET,PULSE,RS485_TX,CC2,ILIM --margins 6,14 --maxrip 10 --soft 0.15
echo CHAIN2-DONE
