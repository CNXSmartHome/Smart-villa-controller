cd "$(dirname "$0")"
for v in T2:FPC T2:SMA T3:FPC; do L=${v%%:*}; A=${v##*:}; E=""; [ "$v" = "T2:FPC" ] && E=1
 LANV=$L ANTV=$A EXPORT=$E timeout 1700 python3 gen_case_evt_r7e.py > run_r7e_${L}_${A}.log 2>&1; echo "$v EXIT $?" >> run_all_r7e.status; done
echo DONE >> run_all_r7e.status
