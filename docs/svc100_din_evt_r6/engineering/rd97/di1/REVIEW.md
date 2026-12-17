# DI1 block recovery checkpoint

This is a verified intermediate connectivity improvement, not routing completion or a fabrication release. Fabrication and 230 VAC energization remain NO-GO.

The canonical board now includes the five DI1 nets: DI1, DI1_A, DI1_C, DI1_S and DI1_T. A local B.Cu GND connection restores C24.2 after zone refill exposed a disconnected return. Native KiCad 10.0.4 refill/save/DRC was repeated on the canonical project. Result: 174 missing connections versus 185 at M4.5; no per-net missing-link regression. The only electrical violation remains the original D20.2 starved thermal. Warning counts remain 135 silk overlap, 130 silk over copper, 127 library footprint mismatch and 3 silk edge clearance. No warnings were suppressed.

Native geometry comparison against completed R3: 103/103 MAINS objects, zero additions/removals, four copper layers. Fresh native schematic XML and bidirectional net-group comparison: 127/127, no exclusive groups or named-net mismatch. Net assignment equality does not imply all board connections are routed.

Copper diff against M4.5: 96 added tracks and 13 added vias, zero removed copper. Only the six stated nets changed. All component positions, pad assignments, zone definitions and unrelated copper remain unchanged. Added copper bounds: x 71.425–107.35, y 86.875–120.125 mm. Power-sequencing reservation x 118–138, y 102–118 mm is untouched. MAINS_ISO outline and layer coverage are unchanged; new copper has zero intersection and minimum geometric distance to MAINS copper is approximately 17.85 mm. Native custom safety rules remain active at 8.5 mm.

Filled-plane audit: 70 islands, zero isolated and zero floating. In2 +3V3 bottlenecks remain approximately 2.7 mm toward ESP32, 3.0 mm toward U3, and 1.6 mm toward LAN. LAN bottleneck is still open engineering work. Mechanical placement, board outline and enclosure keepouts are unchanged; no new courtyard violations occur.

Routing-quality exceptions: DI1 has seven added vias, DI1_A/C/T each two. This is a low-speed input block and is not accepted as a high-speed reference layout. Detours and the segmented local C24 ground tie remain candidates for final simplification. Added copper is not a supply trunk; it must not be used to justify current capacity of power routing. Input filtering/component values and optocoupler topology are unchanged. EMC immunity, input thresholds, relay-noise coupling and hardware function remain unmeasured EVT tests.

`placement-before.png` and `placement-after.png` are geometric F/B copper overlays, not photographic inspection or complete 3D mechanical validation. The inspected images show the retained placement and congested buck/USB corridors, which still need block-level recovery. RD-97 buck candidate A was rejected and is absent from this checkpoint.

Evidence: native-drc.json, fresh.net, fresh-strict-netlist.json, connectivity.json, native-identity.txt, copper-diff.json, insulation.json and planes.txt. The parent engineering scripts and existing `layout_scripts/audit` supply reproduction tools. The native CLI emitted a temporary lock-file cleanup warning after saving the canonical report; successful saved files and independent post-save audits were checked rather than relying on exit status alone.
