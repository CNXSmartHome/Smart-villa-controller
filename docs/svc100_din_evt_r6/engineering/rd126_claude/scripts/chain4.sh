#!/bin/bash
# RD-127: sequential closure of the 9 W6 links; every closed net becomes hard before the next one
export NEG_LAYS=F.Cu,In2.Cu,B.Cu NEG_HW=0.9 NEG_CAP=4000000
F=+5V,+5V_PSU,RLY_5V,RLY_INH_A,GATE3,ARM_Q,PSU_SENSE,PSU_OK,COIL2,VBUS,EN,RLY_INH,COIL3,GATE2,DI4_S,COIL4
cur=r6l/W6n.kicad_pcb; k=0
for n in ETH_SCLK ETH_MOSI LAN_SCLK_B LAN_MOSI_B ETH_RST ETH_MISO CC2 RTS; do
  k=$((k+1)); nxt=r6l/V$k.kicad_pcb
  NEG_FIXED=$F python3 -u ../pipe/closer.py $cur $nxt --nets $n --margins 5,10,16 --maxrip 8 --soft 0.15 | grep -v "^$"
  cur=$nxt; F=$F,$n
done
echo FIXED=$F > r6l/chain4.fixed; echo CHAIN4 $cur
