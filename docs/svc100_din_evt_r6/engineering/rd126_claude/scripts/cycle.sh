#!/bin/bash
# RD-127 closure cycle: (1) sequential closer on the open nets, each closed net becomes hard;
# (2) Freerouting repairs the victims with everything closed so far held fixed. Usage: cycle.sh IN TAG FIXEDFILE
export NEG_LAYS=F.Cu,In2.Cu,B.Cu NEG_HW=0.9 NEG_CAP=6000000
IN=$1; TAG=$2; F=$(cut -d= -f2 $3)
cur=$IN; k=0
for n in $(python3 ../pipe/opens.py $IN | awk 'NR>1{print $1}' | grep -v '^USB_D' | uniq); do
  k=$((k+1)); nxt=r6l/${TAG}c$k.kicad_pcb
  NEG_FIXED=$F,USB_DP,USB_DM python3 -u ../pipe/closer.py $cur $nxt --nets $n --margins 6,12,18 --maxrip 12 --soft 0.15 | grep -v "^$"
  cur=$nxt; F=$F,$n
done
echo FIXED=$F > r6l/$TAG.fixed
NETS=$(python3 ../pipe/opens.py $cur | awk 'NR>1{print $1}' | grep -v '^USB_D' | sort -u | paste -sd,)
echo "closer stage -> $cur ; victims: $NETS"
[ -z "$NETS" ] && { cp $cur r6l/${TAG}F.kicad_pcb; echo DONE; exit 0; }
FR_TIMEOUT=3300 python3 ../pipe/winroute.py $cur r6l/${TAG}F.kicad_pcb --six --fixed "$F,USB_DP,USB_DM" --nets "$NETS" --radius 5 --passes 30 --work r6l/${TAG}fr | grep -v ^unfix
python3 ../pipe/opens.py r6l/${TAG}F.kicad_pcb | grep -v USB_D
