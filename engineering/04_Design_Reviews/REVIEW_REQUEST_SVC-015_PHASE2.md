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

## Round 2 — Codex findings, all fixed

- **P1 (gate #10 not enforced):** added `control_remote_output_allowed()` to
  `control` — false while the engine asserts a blanket failsafe safe-off (presence
  lost, no fallback). New gate ctx field `control_allows_output`; `relay_set` now
  returns `MQTT_GATE_REJ_FAILSAFE` when a local safe-off is active, so MQTT can no
  longer energize against it. (Per-rule OFF-interlock arbitration remains a bench
  item; the blanket-failsafe case — the safety-critical one — is now enforced.)
- **P2 (retained/chunked):** `MQTT_EVENT_DATA` now rejects `e->retain != 0` and
  requires a single complete event (`current_data_offset == 0 && data_len ==
  total_data_len`) before `handle_cmd()`.
- **P2 (integer overflow):** `read_long`/`read_u64` guard `n*10+d` against overflow
  and reject; a huge `relay` is ignored (stays -1 → range-rejected).
- **P2 (future timestamp):** stale gate is now symmetric — `|now - ts| > timeout`
  rejects far-future timestamps too.
- **P3 (full-document parse):** payload must be a single `{...}` object; keys are
  only matched at an object boundary (preceded by `{`/`,`); scalar values must be
  followed by a `,`/`}` delimiter (trailing garbage like `2x` rejected).

New/changed: `control.{h,c}` (arbitration hook), `mqtt_command.{h,c}` (hardened
parser + failsafe/symmetric-stale gate), `mqtt_bridge.c` (retained/chunked reject +
gate wiring), `CMakeLists.txt` (REQUIRES += control). Host tests now +26
(added: failsafe, future-ts, overflow, trailing-garbage, non-object). ALL PASS;
offline strict compile of `mqtt_command.c` + `mqtt_bridge.c` → exit 0.

## Round 3 — Codex findings, both fixed

- **P1 (gate #10 race window):** the failsafe lock was published only at the END
  of the control loop, after `relay_apply_safe()` — an MQTT `relay_set on=true`
  arriving between safe-off and the flag set passed the gate and could stay ON
  until the next tick. Fixed with lock-before-drop ordering in `control.c`:
  - `s_output_safe_locked = true` is now set immediately BEFORE
    `relay_apply_safe()` in the `EVT_PRESENCE_STALE` failsafe paths (both
    builds), and inside `ensure_relays_safe()` (which covers the
    timeout/din-edge re-assert paths, incl. a config reload that disables
    fallback while stale).
  - The end-of-loop publish is now CLEAR-ONLY: the lock is released solely
    after presence has recovered (or, logic-engine build, dry-contact fallback
    substitutes) AND rules were re-evaluated in that same iteration. Side
    effect: the legacy build no longer clears the lock just because
    `fallback_din_enabled` is set (legacy ignores fallback and forces failsafe;
    the old computed publish had that hole).
  - Belt-and-braces in `mqtt_bridge.c`: after a gated `relay_set(on=true)`, the
    bridge re-checks `control_remote_output_allowed()` and undoes the energize
    (ACK `MQTT_GATE_REJ_FAILSAFE`) if the failsafe raced in between its gate
    check and the write. Because the lock is set before outputs drop, a command
    that lands after a safe-off is guaranteed to see the lock here — closing
    the remaining TOCTOU instead of waiting a control tick.
- **P2 (nested-object key match):** `find_value()`'s boundary check (`{`/`,`
  before the key) also matched keys inside nested objects, so
  `{"id":..,"type":..,"source":..,"meta":{"relay":0,"on":true}}` could be read
  as a relay command. `mqtt_cmd_parse()` now enforces the spec's FLAT-object
  shape up front: `payload_is_flat()` rejects any `{`, `[`, `}` or `]` outside
  string literals between the outer braces (escape-aware). This also rejects
  concatenated objects (`{..}{..}`) that the first/last-brace bounds check
  alone admitted. Braces inside string VALUES remain accepted.

Host tests +5 (`nested object rejected`, `nested array rejected`,
`concatenated objects rejected`, `braces inside strings accepted`,
`escaped-quote edge`): `bash tests/host/run.sh` → **ALL PASS** (ASan/UBSan).
Offline strict `-fsyntax-only` of `control.c` (both
`CONFIG_SVC_USE_LOGIC_ENGINE` variants) and `mqtt_bridge.c` → exit 0.
`idf.py build` to be re-confirmed on the Mac before bench.

## Security checklist (§12)
- [x] Command parser bounded; no dynamic/unbounded string ops.
- [x] Remote control explicit opt-in; default off.
- [x] Subscribe to one exact topic; no wildcards.
- [x] Rejected commands ACK an error; never partly apply.
- [x] No secrets in ACK/topics; `mqtt_pass` never published.
- [ ] Bench: confirm presence-stale / control safe-off overrides a remote `relay_set`.
