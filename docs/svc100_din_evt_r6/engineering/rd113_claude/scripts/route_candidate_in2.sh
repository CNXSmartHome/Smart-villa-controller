#!/bin/bash
# route_candidate.sh BASE.kicad_pcb place.json NAME [passes]  -> plc/NAME.routed.kicad_pcb + plc/NAME.result.txt
set -e
H=$(cd "$(dirname "$0")" && pwd); BASE=$1; PJ=$2; N=$3; MP=${4:-15}
mkdir -p plc/$N
python3 $H/apply_place.py $BASE $PJ plc/$N/placed.kicad_pcb
python3 $H/fanout.py plc/$N/placed.kicad_pcb plc/$N/fan.json > plc/$N/fan.log
python3 $H/apply_fanout.py plc/$N/fan.json --kicad plc/$N/fan.snip > /dev/null
python3 $H/build.py plc/$N/placed.kicad_pcb plc/$N/fan.snip - plc/$N/fanned.kicad_pcb 2>/dev/null || python3 - <<P
t=open('plc/$N/placed.kicad_pcb').read(); s=open('plc/$N/fan.snip').read(); k=t.find('\n\t(zone')+1
open('plc/$N/fanned.kicad_pcb','w').write(t[:k]+s+t[k:])
P
python3 $H/winroute.py plc/$N/fanned.kicad_pcb plc/$N/routed.kicad_pcb --global_ --in2 --passes $MP --work plc/$N/fr > plc/$N/route.log 2>&1
python3 $H/clr.py plc/$N/routed.kicad_pcb > plc/$N/result.txt
python3 $H/opens.py plc/$N/routed.kicad_pcb >> plc/$N/result.txt
python3 $H/courtyard.py plc/$N/routed.kicad_pcb >> plc/$N/result.txt
