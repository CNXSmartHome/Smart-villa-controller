#!/bin/bash
export NEG_LAYS=F.Cu,In2.Cu,B.Cu NEG_HW=0.9 NEG_CAP=4000000
F=+5V,+5V_PSU,RLY_5V,RLY_INH_A,GATE3,ARM_Q,PSU_SENSE,PSU_OK,COIL2,VBUS,EN,RLY_INH,COIL3,GATE2,DI4_S,COIL4
cur=r6l/W6.kicad_pcb; k=0
for n in ETH_SCLK ETH_MOSI ETH_MISO LAN_SCLK_B LAN_MOSI_B ETH_RST ETH_CS ETH_INT LAN_3V3 CC2; do
  k=$((k+1)); nxt=r6l/Y$k.kicad_pcb
  NEG_FIXED=$F python3 -u ../pipe/closer.py $cur $nxt --nets $n --margins 5,10,16 --maxrip 6 --soft 0.15 | grep -v "^$"
  cur=$nxt; F=$F,$n
done
cp $cur r6l/Yend.kicad_pcb; echo CHAIN3 $cur
