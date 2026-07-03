# 41 - Smart Pool Villa by CNX Brief

Status: Draft context brief for Claude  
Owner: ChatGPT/Codex architecture, Claude firmware implementation  
Related specs: `docs/40_MQTT_CNX_INTEGRATION.md`, `docs/30_HAL_ARCHITECTURE.md`,
`docs/10_SECURITY_STANDARD.md`

This document gives Claude the working context for integrating SVC-100 with a
"Smart Pool Villa by CNX" deployment. It is intentionally a product/integration
brief, not permission to add vendor-specific shortcuts into firmware.

## 1. Intent

Smart Pool Villa by CNX should be treated as a villa-level control experience
that may include pool, lighting, occupancy, safety inputs, and guest/service
workflows. SVC-100 remains the local industrial controller underneath it.

The firmware must stay:

- Standalone first: pool/villa automation must keep working without CNX, broker,
  cloud, Home Assistant, or internet.
- Safe first: relay safe-off and local failsafe always override remote requests.
- Generic at the firmware boundary: CNX-specific app/API translation belongs in
  a bridge, gateway, Node-RED flow, Home Assistant integration, or backend
  service unless a later task explicitly approves a firmware-specific adapter.

## 2. Expected Villa Hardware

The exact CNX hardware list is not yet frozen in this repo. Use this as the
expected integration model until owner-supplied wiring/schematics supersede it.

| Villa function | Likely physical signal | SVC mapping |
|---|---|---|
| Pool pump | Relay contactor/control input | Relay output |
| Pool light | Relay or lighting controller input | Relay output |
| Garden/landscape light | Relay or lighting controller input | Relay output |
| Room/AC enable | Relay or dry-contact enable input | Relay output |
| Door contact | Dry contact | Digital input |
| Keycard holder | Dry contact | Digital input |
| Leak alarm | Dry contact / alarm relay | Digital input + health/fault event |
| Smoke/fire alarm | Dry contact / alarm relay | Digital input + health/fault event |
| Occupancy/mmWave | RS485 Modbus or dry contact S1/S2 | Presence service |
| Service override | Switch/dry contact | Digital input / local rule |
| Config/provision | Physical config button/AP mode | Provisioning path only |

Important hardware assumptions:

- SVC relay outputs are dry contacts. They should switch a contactor/control
  input, not directly switch high-current pool equipment unless the electrical
  design explicitly rates it.
- Relay safe state is de-energized. Firmware and wiring should define which
  loads turn off when the relay is de-energized.
- Critical safety devices such as leak/smoke must be wired so local safety still
  works if Wi-Fi/MQTT/CNX is down.
- For KinCony targets, IO may be behind PCF8574 expanders. Do not hard-code
  relay/input counts; use the HAL profile once SVC-024 is complete.

## 3. Integration Boundary

Preferred architecture:

```text
CNX mobile app / dashboard
        |
        | CNX API, webhook, or MQTT client
        v
CNX bridge / local broker / Node-RED / Home Assistant
        |
        | MQTT over LAN/VPN
        v
SVC MQTT bridge
        |
        | internal service APIs / control arbitration
        v
SVC control, relay, digital input, presence, health
```

Firmware should expose a stable MQTT contract. The bridge maps CNX concepts to
SVC topics. This keeps the controller usable for CNX, Home Assistant, Node-RED,
and a future custom dashboard without locking firmware to one app.

Do not implement direct CNX cloud/app reverse-engineering in firmware unless a
future task explicitly provides the protocol and security review.

## 4. Firmware Status

Current relevant status:

- SVC-015 Phase 0 is approved: MQTT config schema, sanitizer, Web UI whitelist,
  and `mqtt_pass` write-only behavior are in place.
- SVC-015 Phase 1 is the correct next firmware layer: telemetry publisher only.
  It must not subscribe to command topics or control relays.
- SVC-015 Phase 2 is the command subscriber and must have a separate Codex
  security review before bench testing.

Phase boundaries:

| Phase | Allowed |
|---|---|
| Phase 0 | Config only: host/port/user/pass/client_id/prefix/TLS flags |
| Phase 1 | Publish telemetry: status, IO, presence, health, config/public |
| Phase 2 | Subscribe to commands, ACK results, gated relay control |
| Phase 3 | CNX-specific bridge profile after CNX API/topic shape is known |

## 5. CNX Object Mapping

Use this mapping for UI/bridge planning. Firmware should publish enough state
for a bridge to build these objects.

| CNX app object | SVC telemetry | Future command path |
|---|---|---|
| Villa online/offline | `<base>/availability` | None |
| Controller health | `<base>/health` | None |
| Pool pump status | `<base>/io` relay mask + labels | Phase 2 `relay_set` after gates |
| Pool light status | `<base>/io` relay mask + labels | Phase 2 `relay_set` after gates |
| Room occupied/vacant | `<base>/presence` | Local rules only |
| Door/keycard status | `<base>/io` input mask + labels | None |
| Leak/smoke alert | `<base>/health` or `<base>/event` | None; local safe action wins |
| Check-in scene | Future scene abstraction | Phase 2/3, gated |
| Check-out scene | Future scene abstraction | Phase 2/3, gated |
| Pool service mode | Config/profile or scene | Phase 2/3, time-limited and gated |

## 6. MQTT Topic Expectations

Use the topic contract from `docs/40_MQTT_CNX_INTEGRATION.md`.

Default base:

```text
svc/<board_id>/<client_id-or-device_name>
```

Important published topics:

- `<base>/availability`
- `<base>/status`
- `<base>/io`
- `<base>/presence`
- `<base>/health`
- `<base>/config/public`
- `<base>/event`
- `<base>/cmd_ack` in Phase 2 only

Command topic is Phase 2 only:

```text
<base>/cmd
```

Command topics must not be retained. Passwords must never appear in topic names,
published state, logs, or GET responses.

## 7. Security And Safety Rules For Claude

These are non-negotiable:

- No unauthenticated relay or physical-output control.
- No password in URL, topic name, log output, published MQTT state, or
  `GET /api/config`.
- MQTT telemetry can be enabled without remote control.
- `mqtt_allow_remote_control` defaults to 0 and is not enough by itself. Every
  command still needs the Phase 2 remote-control gate.
- Broker down must not block boot, control loop, relay safe-off, or local rules.
- Bad JSON, oversized payload, unknown command, stale command, out-of-range relay,
  health fault, or unprovisioned state must reject fail-closed.
- MQTT adapter must not call low-level GPIO or HAL directly to energize outputs.
  Use the existing service/control path after gates, or post a bounded command
  event for control arbitration.

## 8. Data CNX Needs From Owner

Before a CNX-specific bridge/profile is implemented, collect:

- CNX app name/version and whether it supports MQTT directly.
- Broker location: local villa LAN, cloud, VPN, or gateway.
- Authentication model: MQTT username/password, TLS, client certificate, or app
  API token.
- Desired topic shape if CNX requires fixed topics.
- Relay labels per villa type: pool pump, pool light, garden, room/AC, spare.
- Input labels per villa type: door, keycard, leak, smoke, service override.
- Whether remote control is allowed for pool pump and under what conditions.
- Required service/maintenance mode behavior.
- Whether occupancy should control AC/light directly or only publish telemetry.

## 9. Recommended Next Claude Task

If assigned SVC-015 Phase 1, Claude should implement/review only telemetry:

```text
Implement or complete SVC-015 Phase 1 telemetry publisher for Smart Pool Villa by CNX:
- Publish availability/status/io/presence/health/config_public using the existing MQTT config.
- Keep MQTT optional and non-fatal; broker down must not affect standalone control.
- Do not add command subscription.
- Do not add relay control over MQTT.
- Ensure all JSON is bounded and escaped.
- Ensure config_public never includes wifi_pass, setup_password, mqtt_pass, tokens, or secrets.
- Add/keep host tests for payload builders and truncation behavior.
- Leave Phase 2 command subscriber for a separate security-reviewed task.
```

## 10. Bench Checklist

For the first CNX bench run:

- Boot with MQTT disabled: SVC works standalone.
- Enable MQTT with broker down: boot/control still works; no crash or blocking.
- Enable MQTT with broker up: retained state publishes.
- Confirm `config/public` contains no secrets.
- Confirm `GET /api/config` contains no `wifi_pass`, `setup_password`, or
  `mqtt_pass`.
- Confirm relay safe-off on cold boot and EN reset.
- Confirm no command topic is subscribed in Phase 1.
- Confirm CNX bridge/dashboard can observe pool/villa state without controlling
  outputs.

