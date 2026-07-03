# Review Request — SVC-015 Phase 2 (MQTT command subscriber, gated)

- **Date:** 2026-07-03
- **Author:** Claude (implementer)
- **Reviewer:** Codex
- **Spec:** `docs/40_MQTT_CNX_INTEGRATION.md` §6 (command contract), §7 (gate), §11, §12
- **Security-critical:** this phase enables **remote relay control** — OFF by
  default, gated on every command.

## What changed (on top of Phase 1)

| File | Change |
|------|--------|
| `mqtt_command.h` / `mqtt_command.c` (new) | **Pure, host-tested** bounded flat-JSON parser (no alloc/recursion), 10-gate remote-control check (spec §7), and bounded/escaped ACK builder. |
| `mqtt_bridge.c` | Subscribe to `<base>/cmd` ONLY on connect; `MQTT_EVENT_DATA` → `handle_cmd()` → parse → gate → act → ACK on `<base>/cmd_ack`. |
| `CMakeLists.txt`, `tests/host/run.sh` | add `mqtt_command.c`. |
| `tests/host/test_main.c` | +20 asserts (`test_mqtt_command`). |

## Safety model (please verify)

- **Subscribe to a single exact topic** `<base>/cmd` — no `#`/`+` wildcards.
- `relay_set` runs the SAME service path as the Web UI (`relay_set()`), **only
  after `mqtt_cmd_gate()` returns OK**. The bridge never calls GPIO/HAL directly.
- **Gate order (relay_set):** provisioned → connected → `allow_remote_control` →
  relay in range → no latched fault → not stale (`ts_ms` vs `command_timeout_ms`).
  Any failure ⇒ reject + ACK error, never a partial apply.
- `ping` / `config_reload` need only a live connection (they don't drive outputs);
  `scene` ⇒ `unsupported`; unknown type ⇒ rejected.
- **Remote control OFF by default** (`mqtt_allow_remote_control` defaults 0), so a
  `relay_set` is rejected with `remote control disabled` until an installer opts in.
- Bad/oversized (>1024) / malformed JSON ⇒ `bad json` ACK (with empty id).

## Known limitation (by design, Phase 2)

- **Gate #10 "local failsafe wins"** is only partially enforced here: a gated
  `relay_set` calls `relay_set()` like the Web UI, and the control loop / presence
  safe-off re-asserts on its next cycle. The `fault_latched` gate blocks commands
  during a latched fault. Full "MQTT can never re-energize against an active
  safe-off decision" arbitration is a control-layer concern to confirm on the bench.
- Single-chunk command payloads only (commands are small); chunked delivery is
  ignored.

## Verification
- `bash tests/host/run.sh` → **ALL PASS**, incl. `test_mqtt_command` (20 asserts:
  parse valid/missing-id/malformed/oversized/unknown; gate remote-off/all-pass/
  unprovisioned/fault/range/stale/disconnected/scene; ACK well-formed/escaped/
  truncation→-1).
- Offline strict compile (`-O2 -Werror=format-truncation`) of `mqtt_command.c` +
  `mqtt_bridge.c` → exit 0.
- `idf.py build` (esp32s3) on the Mac: **PASS** (confirm esp-mqtt subscribe API).

## Security checklist (§12)
- [x] Command parser bounded; no dynamic/unbounded string ops.
- [x] Remote control explicit opt-in; default off.
- [x] Subscribe to one exact topic; no wildcards.
- [x] Rejected commands ACK an error; never partly apply.
- [x] No secrets in ACK/topics; `mqtt_pass` never published.
- [ ] Bench: confirm presence-stale / control safe-off overrides a remote `relay_set`.
