#!/bin/bash
# RD-122 block 2 (inhibit/watchdog) sequencing: each closed control net becomes hard before the next one
export NEG_LAYS=F.Cu,In2.Cu,B.Cu NEG_HW=0.9 NEG_CAP=4000000
P=+5V,+5V_PSU,RLY_5V
F=$P,RLY_INH_A,GATE3,ARM_Q,PSU_SENSE,PSU_OK,COIL2,VBUS
NEG_FIXED=$F python3 -u ../pipe/closer.py r6l/S6.kicad_pcb r6l/S7.kicad_pcb --nets EN --margins 6,14 --maxrip 15 --soft 0.15
NEG_FIXED=$F,EN python3 -u ../pipe/closer.py r6l/S7.kicad_pcb r6l/S8.kicad_pcb --nets RLY_INH --margins 6,14 --maxrip 15 --soft 0.15
NEG_FIXED=$F,EN,RLY_INH python3 -u ../pipe/closer.py r6l/S8.kicad_pcb r6l/S9.kicad_pcb --nets COIL3,GATE2,DI4_S,RLY1_CTRL,RLY2_CTRL,RLY3_CTRL,RLY4_CTRL,GATE1,GATE4,COIL1,COIL4,RLY_ARM,ARM_B,ARM_CX,ARM_RC,Q5B,Q6B --margins 6,14 --maxrip 10 --soft 0.15
echo CHAIN1-DONE
