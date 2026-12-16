# Joint R12 / +5V experiment — not accepted into canonical

Scope: replace +5V segments 02e0ce32-eb75-49ef-8aba-3330770394a9
and 2ffed861-dd47-49c0-ab46-97136b61122a only, within x120.2–122.1,
y109.4–112.5 including copper width; keep both external endpoints and 0.8 mm
width. Move R12 west by 0.15 mm and add its PSU_SENSE reconnection stub.
All other tracks, vias, footprint placements, zones and rules protected.
No power-width reduction; current/thermal assessment remains outstanding.

First -0.30 mm R12 candidate failed native clearance at 0.1778 mm versus
0.2 mm. Revised -0.15 mm candidate, including fp-lib-table and svc_din.pretty,
passed native DRC except the existing D20.2 starved thermal. Missing links
remain 185. Native reports and boards are in /tmp/svc100-r12-joint-v2.

PSU_OK routing attempt used both KICAD_RIP_PREEXISTING=0 and
KICAD_RECONCILE_RIP_ESCALATION=0. All 1337 existing copper objects plus
footprints were explicitly KiCad-locked on the routing copy. The engine
reported locked blockers and refused to rip them. It returned zero while
reporting PSU_OK failed, zero routes and zero vias; no completion accepted.

Supplemental geometric search over 5600 candidate via centres (0.05 mm grid,
x121–124.95/y109.5–112.95) found no straight F.Cu escape plus 0.5/0.25 mm
via at >=0.25 mm other-net clearance and >=0.1 mm pad separation. This
does not exclude bent escapes or a larger placement change.

The detour alone has not solved PSU_OK, so canonical remains unchanged.
Next investigation must jointly optimize via escape and local passives,
not repeat the same router settings. No architectural blocker demonstrated.
Fabrication and 230 VAC NO-GO; final routing package not complete.
