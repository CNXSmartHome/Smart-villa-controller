# Rotated R12 trials — rejected pending PSU_SENSE recovery

2026-12-17. Canonical M4.5 remains untouched.

Bounded escape search (escape_search.py) on the joint translation candidate
visited 576 reachable grid cells but found no usable 0.5/0.25 mm via escape
at 0.25 mm signal clearance. This is a grid-screening result, not a global
proof of unroutability. placement_scan.py likewise found no candidate in its
limited rectangular search with direct via escapes on both ends; courtyards
were not part of that screening.

Materially different trial: rotate R12 180 degrees at its original centre,
remove only PSU_SENSE segment 492a6062-dded-45e0-9002-51fe4fd45faf.
Native refill/DRC before routing: only original D20.2 starved thermal;
186 open connections (one intentional PSU_SENSE regression on a copy).
Fresh strict net groups 127/127 PASS; native MAINS identity 103/103 PASS.

Two routing trials: rotation alone; rotation combined with the earlier local
+5V detour. Each used 0.2 mm signal width and 0.2 mm default signal clearance,
as in the existing PSU_SENSE routing/project rules. No custom insulation rule
was changed. Via diameter/drill 0.5/0.25 mm, same-pad spacing 0.1 mm. All
pre-existing copper and footprints locked, both rip escalation variables zero.
Both reported PSU_OK connected, PSU_SENSE still open. Neither is accepted.

Rotation-only selectively imported trial: +10 PSU_OK segments/+1 via,
-1 PSU_SENSE segment, R12 rotation only. Allowed-net copper diff PASS;
zone definitions/pad net assignments unchanged. Strict netlist groups PASS.
File /tmp/svc100-r12-rotate/check.kicad_pcb is disposable and is NOT canonical.
Native DRC of that selectively imported trial completed: 185 unconnected
items. Thus the total has not improved over M4.5; the traded connection is
not a completed milestone. Report: /tmp/svc100-r12-rotate/check.json.

No final review archive, fabrication permission, or mains permission exists.
Further work must solve BOTH resistor endpoints, not accept the traded open.
