# Hardware ↔ firmware interface conflict log (supporting Codex)

Rule: Claude does not edit firmware. Every conflict is recorded here, in the interface spec, and in AI_TASK_QUEUE. A hardware change follows R7I change control only.

| # | Date | Found by | Topic | Hardware (R7I) | Firmware (Codex @47e3464) | Status / owner |
|---|---|---|---|---|---|---|
| I7-1 | 2026-12-21 | Claude | Presence sensor required | RS-485 J2 for the presence sensor (optional on site) | profile `require_presence_modbus=true` → without a sensor the board stays in failsafe and the relays cannot be commanded | OPEN — USER + CODEX decide (sensor required in the pilot, or a profile option) |
| I7-2 | 2026-12-21 | Claude | Stuck SET from a cable fault | SET IO13 on the HMI cable | long press → provisioning, no timeout | OPEN — CODEX (FW-05) |
| I7-3 | 2026-12-21 | Claude | Build target | WROOM-32UE-N4 (classic esp32) | no target guard (F16) | OPEN — CODEX |
| I7-4 | 2026-12-21 | Claude | HMI relay LEDs / J6-7…10 | NC + DNP | firmware drives nothing on these pins | CLOSED (matches) |
| I7-5 | 2026-12-21 | Claude | J3-8 5V FIELD | not powered (F5 DNP) | firmware does not use it | CLOSED (matches) — say "not powered in EVT" in the UI/docs if it is shown |
