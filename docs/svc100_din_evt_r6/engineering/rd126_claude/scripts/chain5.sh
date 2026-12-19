#!/bin/bash
export NEG_LAYS=F.Cu,In2.Cu,B.Cu NEG_HW=0.9 NEG_CAP=6000000
F=+5V,+5V_PSU,RLY_5V,RLY_INH_A,GATE3,ARM_Q,PSU_SENSE,PSU_OK,COIL2,EN,RLY_INH,COIL3,GATE2,DI4_S,COIL4,ETH_SCLK,ETH_MOSI,LAN_SCLK_B,LAN_MOSI_B,ETH_RST,RTS
NEG_FIXED=$F,VBUS python3 -u ../pipe/closer.py r6l/V8u.kicad_pcb r6l/V9.kicad_pcb --nets ETH_MISO --margins 8,16 --maxrip 14 --soft 0.15
F=$F,ETH_MISO
NEG_FIXED=$F python3 -u ../pipe/closer.py r6l/V9.kicad_pcb r6l/V10.kicad_pcb --nets CC2 --margins 8,16 --maxrip 10 --soft 0.15
F=$F,CC2
NEG_FIXED=$F python3 -u ../pipe/closer.py r6l/V10.kicad_pcb r6l/V11.kicad_pcb --nets VBUS --margins 6,12 --maxrip 10 --soft 0.15
echo FIXED=$F,VBUS > r6l/chain5.fixed; echo CHAIN5
