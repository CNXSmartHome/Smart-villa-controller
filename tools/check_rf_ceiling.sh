#!/usr/bin/env bash
# RG-RF1 (RD-177): fail if a built SVC-100 DIN image could exceed the RF ceiling.
# Usage: tools/check_rf_ceiling.sh <path/to/sdkconfig>   (exit 0 = OK)
set -euo pipefail
cfg="${1:-sdkconfig}"
[ -f "$cfg" ] || { echo "RG-RF1: $cfg not found"; exit 2; }
if ! grep -q '^CONFIG_SVC_TARGET_SVC100_DIN_EVT=y' "$cfg"; then
    echo "RG-RF1: not an SVC-100 DIN EVT build; nothing to check"; exit 0
fi
fail=0
phy=$(sed -n 's/^CONFIG_ESP_PHY_MAX_WIFI_TX_POWER=//p' "$cfg")
svc=$(sed -n 's/^CONFIG_SVC_WIFI_MAX_TX_POWER_DBM=//p' "$cfg")
cc=$(sed -n 's/^CONFIG_SVC_WIFI_COUNTRY="\(.*\)"/\1/p' "$cfg")
[ -n "$phy" ] && [ "$phy" -le 15 ] || { echo "RG-RF1 FAIL: ESP_PHY_MAX_WIFI_TX_POWER='$phy' (> 15 or missing)"; fail=1; }
[ -n "$svc" ] && [ "$svc" -le 15 ] || { echo "RG-RF1 FAIL: SVC_WIFI_MAX_TX_POWER_DBM='$svc' (> 15 or missing)"; fail=1; }
[ "$cc" = "TH" ] || { echo "RG-RF1 FAIL: SVC_WIFI_COUNTRY='$cc' (expected TH)"; fail=1; }
[ "$fail" -eq 0 ] && echo "RG-RF1 OK: PHY cap ${phy} dBm, policy ${svc} dBm, country ${cc}"
exit "$fail"
