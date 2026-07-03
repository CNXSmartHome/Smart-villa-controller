# 11 — Bench Test Procedure (SVC-015 MQTT: telemetry + gated commands)

Validates the MQTT telemetry publisher (Phase 1) and the gated command subscriber
(Phase 2) on real hardware against a real broker, before SVC-015 is marked Done.
Complements `10_Bench_Test_SVC-014_WebUI.md` (Web UI / config). Subordinate to
`docs/00_PROJECT_BIBLE.md`, `docs/10_SECURITY_STANDARD.md`, and
`docs/40_MQTT_CNX_INTEGRATION.md` (§7 gate, §12 security).

> SAFETY: bench only. **Non-hazardous loads** (status LED / buzzer / low-voltage
> lamp per relay). Do NOT connect mains or pool pumps. The point of §5–§6 is to
> prove a remote command can NEVER energize a relay against a local safe-off.

## 0. Setup

- [ ] Broker on the LAN: **Mosquitto** (`mosquitto -v`) or Node-RED's broker.
- [ ] Device provisioned; MQTT configured via Web UI / `POST /api/config`:
      `mqtt_enabled=1`, `mqtt_host=<broker-ip>`, `mqtt_port=1883`,
      `mqtt_topic_prefix=svc/svc100_reva/villa12` (call this `BASE`),
      `mqtt_allow_remote_control=0` (default). Reboot (Phase 1 snapshots config at
      start).
- [ ] Observer terminal subscribed to everything:
      `mosquitto_sub -h <broker> -t "svc/svc100_reva/villa12/#" -v`
- [ ] Shorthand: `BASE=svc/svc100_reva/villa12`.

## 1. Availability + LWT

- [ ] On connect, `"<BASE>/availability"` retains `online`.
- [ ] Kill power / pull the network: broker publishes the LWT
      `"<BASE>/availability" = offline` (retained).
- [ ] On reconnect it returns to `online`.

## 2. Telemetry (Phase 1) — retained state

Observe these retained topics appear on connect and refresh (~10 s):

- [ ] `<BASE>/status` — `{schema,board_id,device_name,fw,uptime_ms,presence,health,fault,provisioned}`.
- [ ] `<BASE>/io` — relay/input counts, masks, labels.
- [ ] `<BASE>/presence` — `state` = occupied/empty/unknown.
- [ ] `<BASE>/health` — status, fault, events_dropped.
- [ ] `<BASE>/config/public` — device/net/MQTT installer fields.
- [ ] **`config/public` contains NO secret** — grep the payload: `mqtt_pass`,
      `wifi_pass`, `setup_password` must be absent.
- [ ] **status and health agree**: force a fault (per §6) and confirm `status.health`
      is not `ok` while `health` shows the fault (no hard-coded ok).

## 3. Command gate — remote control OFF (default)

`mqtt_allow_remote_control = 0`.

```bash
mosquitto_pub -h <broker> -t "$BASE/cmd" \
  -m '{"id":"c1","type":"relay_set","relay":0,"on":true,"source":"bench"}'
```

- [ ] Relay 0 does **NOT** change.
- [ ] `<BASE>/cmd_ack` publishes `{"...","id":"c1","ok":false,"error":"remote control disabled",...}`.

## 4. Command gate — remote control ON

Set `mqtt_allow_remote_control=1` via Web UI, reboot, then:

- [ ] `relay_set relay=0 on=true` → relay 0 energizes; `cmd_ack ok:true`;
      the change is visible in the Web UI (`GET /api/io`) and `<BASE>/io`.
- [ ] `relay_set relay=0 on=false` → de-energizes; `ok:true`.
- [ ] `ping` → `cmd_ack ok:true`. `config_reload` → state topics republished, `ok:true`.
- [ ] `relay=9` (out of range) → `ok:false, error:"relay out of range"`.
- [ ] `{"id":"s","type":"scene","source":"bench"}` → `ok:false, error:"unsupported"`.

## 5. Malformed / replay / chunked (must all reject)

- [ ] **Retained command:** `mosquitto_pub -r -t "$BASE/cmd" -m '{...relay_set...on:true}'`
      → relay does NOT actuate (retained commands are ignored). Clear it afterwards
      with `mosquitto_pub -r -t "$BASE/cmd" -n`.
- [ ] **Bad JSON:** `-m 'not json'` → `cmd_ack ok:false, error:"bad json"`; no actuation.
- [ ] **Non-object:** `-m '"id":"x","type":"ping"'` → rejected (`bad json`).
- [ ] **Oversized:** payload > 1 KB → rejected; no actuation.
- [ ] **Trailing garbage:** `-m '{"id":"g","type":"relay_set","relay":0x,"on":true,"source":"b"}'`
      → relay stays unset → `relay out of range` (no wrap/UB).
- [ ] **Stale ts:** with `mqtt_command_timeout_ms=5000`, send `relay_set` with
      `ts_ms` 60 s in the past → `ok:false, error:"stale command"`. Repeat with a
      far-future `ts_ms` → also `stale command`.

## 6. Local failsafe wins (the critical case — gate #10)

Prove a remote command cannot override a safety safe-off:

- [ ] With remote control ON and relay 0 driven ON by a remote command, force a
      **presence-stale failsafe** with NO dry-contact fallback (disconnect the
      mmWave / let RS485 go stale). Control drives relays safe-off.
- [ ] Immediately send `relay_set relay=0 on=true` **repeatedly/fast** →
      `cmd_ack ok:false, error:"local failsafe safe-off active"`; relay 0 stays
      **de-energized** (scope the coil driver — no energize pulses).
- [ ] Restore presence → `control_remote_output_allowed()` clears → a fresh
      `relay_set` is accepted again.
- [ ] **Fault latched:** trigger a latched fault (per §7 of doc 10 / health) →
      any `relay_set` → `ok:false, error:"fault latched; safe-off"`.

## 7. Standalone unaffected

- [ ] Stop the broker: device keeps running local rules; relays follow presence/
      inputs; no crash, watchdog stable. Restart broker → retained state republishes.
- [ ] `mqtt_enabled=0`: no MQTT traffic at all; unit fully standalone.

## 8. Decision gate (SVC-015 → Done)

- [ ] §3–§6 all pass: remote control off-by-default; every malformed/replayed/stale
      command rejected with an ACK; **local failsafe overrides remote relay_set**;
      fault latched rejects.
- [ ] §2 secrets never published; telemetry accurate.
- [ ] `bash tests/host/run.sh` green; `idf.py build` clean.

## Sign-off

| Role | Name | Result | Date | Notes |
|------|------|--------|------|-------|
| Executor (bench) | | | | |
| Codex (review) | | | | |
| CTO (sign-off) | | | | |
