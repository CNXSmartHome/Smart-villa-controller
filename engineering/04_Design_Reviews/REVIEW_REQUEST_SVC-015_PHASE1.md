# Review Request — SVC-015 Phase 1 (MQTT telemetry publisher)

- **Date:** 2026-07-03
- **Author:** Claude (implementer)
- **Reviewer:** Codex (re-confirm — round 1 findings fixed)
- **Spec:** `docs/40_MQTT_CNX_INTEGRATION.md` §10 Phase 1, §11, §12
- **Scope:** PUBLISH-ONLY telemetry. **No** command subscriber, **no** relay
  control, **no** remote actuation. Inert unless MQTT enabled AND provisioned.

## Component: `components/mqtt_bridge`

| File | Role |
|------|------|
| `include/mqtt_payloads.h` / `mqtt_payloads.c` | **Pure, host-tested** bounded/escaped JSON builders: status, io, presence, health, config/public. Return `-1` on truncation (never partial JSON). `config_public` reads only non-secret fields. |
| `include/mqtt_bridge.h` / `mqtt_bridge.c` | Thin esp-mqtt client: LWT `availability=offline`, publish `online` + retained state on connect, republish every 10 s. NO subscribe. |
| `CMakeLists.txt` | REQUIRES svc_common storage svc_hal relay dinput presence health eventbus; PRIV_REQUIRES mqtt esp_timer esp_app_format. |

Wired into `app_main` bringup_optional (after webui); `main` REQUIRES += mqtt_bridge.

## Round 1 — Codex findings, all fixed

- **P2 (status vs health):** status hard-coded `health="ok"`/`fault=false`. **FIXED:**
  `publish_state()` calls `health_get()` once and feeds `health_status_str(hr.status)`
  + `hr.fault_latched` into BOTH status and health — they can no longer disagree.
- **P2 (publish before provisioned):** **FIXED:** `mqtt_bridge_start()` now also gates
  on `cfg->provisioned && cfg->setup_password[0] != '\0'` (installer config is
  privileged) — an un-provisioned unit stays silent even with a stray `mqtt_enabled`.
- **P3 (snapshot staleness):** **DOCUMENTED:** config is snapshotted at start; changing
  MQTT settings via the Web UI requires a reboot in Phase 1 (live reload deferred).
- **P3 (`.DS_Store`):** confirmed gitignored (`git add components/mqtt_bridge` stages
  only the 5 real files); physical files cleaned on the workstation.

## Verification
- `bash tests/host/run.sh` → **ALL PASS** (incl. 11 payload tests: well-formed
  status/io/presence/health, `config_public` leaks NO secret — `mqtt_pass`/`wifi_pass`/
  `setup_password` absent, `-1` on truncation, quote-escaping).
- Offline strict compile (`-O2 -Werror=format-truncation`) of `mqtt_payloads.c`,
  `mqtt_bridge.c`, `app_main.c` → exit 0.
- **`idf.py build` (esp32s3) on the Mac: PASS** — esp-mqtt links, `.bin` built. Pushed.

## Security checklist (§12)
- [x] No subscribe / no `MQTT_EVENT_DATA` / no command parser / no relay control.
- [x] `mqtt_pass` never published (config/public excludes it; verified by test).
- [x] No passwords in URL or topic names; broker creds only in client config.
- [x] Bounded payloads; truncation → drop (never partial JSON).
- [x] Remote control not implemented; telemetry is opt-in (enabled + provisioned).
- [ ] (Phase 2, out of scope) command subscriber, remote-control gate, ACK.
