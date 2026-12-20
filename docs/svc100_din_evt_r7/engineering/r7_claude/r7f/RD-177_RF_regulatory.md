# RD-177 — RF regulatory configuration (Wi-Fi, Thailand)

Status: **policy code + host tests + release-gate script done. STA/AP/reconnect/reboot/factory-reset flows verified by design only (Wi-Fi bring-up is still a TODO in netmgr). No RF measurement performed.**

## 1. Targets
| Parameter | Value | Basis |
|---|---|---|
| Country | `TH`, channels 1–13, `WIFI_COUNTRY_POLICY_MANUAL` | NBTC 2.4 GHz WLAN; manual so a foreign AP beacon cannot change it |
| Conducted TX ceiling | **15 dBm** (`esp_wifi_set_max_tx_power(60)`, 0.25 dBm units) | engineering target (request) |
| Antenna (assumed) | 3.0 dBi peak, ~0.3 dB U.FL cable loss | **to be confirmed** against the antenna datasheet of the part in the BOM |
| Expected e.i.r.p. | 15 + 3.0 − 0.3 ≈ **17.7 dBm** (≈ 59 mW) | limit 20 dBm (100 mW) → 2.3 dB margin, to be confirmed by measurement |

## 2. Three-layer ceiling
1. `CONFIG_ESP_PHY_MAX_WIFI_TX_POWER=15` — PHY init cap compiled into the image (`sdkconfig.defaults.svc100din`).
2. `CONFIG_SVC_WIFI_MAX_TX_POWER_DBM` — Kconfig `range 2 15`, plus `_Static_assert(≤ 15)` in `netmgr_rf_policy.c`: a build with a higher value fails to compile.
3. `netmgr_rf_tx_power_qdbm()` — every runtime request is clamped to the ceiling; `netmgr_rf_apply()` sets country + power and **reads back**; if the readback exceeds the ceiling it returns `ESP_ERR_INVALID_STATE` and the caller must stop the radio.

No NVS/config/Web UI/MQTT field exists that sets TX power or country — so a configuration change cannot raise it. An OTA image is a new build and must pass **RG-RF1** (`tools/check_rf_ceiling.sh <sdkconfig>`), which fails on PHY cap > 15, policy > 15, or country ≠ TH (self-tested: OK and FAIL cases).

## 3. Mode / lifecycle analysis (by design)
esp_wifi resets TX power on `esp_wifi_start()`; therefore `netmgr_rf_apply()` must be called after every start and every `esp_wifi_set_mode()`. Comment placed at the netmgr TODO.

| Flow | Risk | Control |
|---|---|---|
| STA connect | AP country IE could widen channels/power | MANUAL policy; apply after start |
| AP provisioning (SoftAP / APSTA) | mode change resets power | apply after `set_mode` |
| Reconnect (same mode) | none (power persists while started) | — |
| Reboot / panic / OTA reboot | new boot → defaults | PHY cap 15 dBm active from first TX even before apply |
| Factory reset | erases NVS only | ceiling is in the image, not NVS |
| OTA to a different build | new image could carry other config | RG-RF1 release gate on every image; rollback image also built under RG-RF1 |

**Verification pending** (needs the netmgr Wi-Fi implementation, which is outside RD-177): log line `country TH ch 1-13 manual, max TX 15.00 dBm` after each start/mode change; `esp_wifi_get_max_tx_power()` = 60 in STA, AP and APSTA; repeat after reboot, factory reset, OTA and rollback.

## 4. RF test plan (not performed)
**Conducted** (U.FL → 20 dB attenuator → spectrum analyser / power meter, gated on bursts):
1. 802.11b 1 Mbps, g 6 Mbps, n MCS0 and MCS7 HT20; channels 1, 7, 13.
2. Max output power vs 15 dBm target (pass: ≤ 15.5 dBm incl. tolerance; flag > 15).
3. Occupied bandwidth, PSD (≤ 10 dBm/MHz e.i.r.p. check), band-edge at ch 1/13, spurious 30 MHz–12.75 GHz.
4. Repeat in STA, SoftAP provisioning and after factory reset / OTA.
5. Firmware: RF test build with `esp_phy` cert-test / fixed-channel mode — build under RG-RF1.

**Radiated** (accredited lab / OTA chamber, unit in DIN enclosure on rail, antenna in final position):
1. e.i.r.p. per channel → confirm ≤ 20 dBm (expected ~17.7).
2. Antenna pattern / TRP; effect of the metal consumer-unit enclosure.
3. Radiated spurious and receiver blocking as required by the NBTC standard and the certifying lab.
4. Co-location with RS485 and LAN option fitted.

## 5. Not claimed
No measurement, no certification, no NBTC filing. The ESP32-WROOM-32UE module certification does not by itself cover this product configuration.
