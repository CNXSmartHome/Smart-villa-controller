# RD-90–92 execution evidence (not a routing milestone)

R3 provenance: e376d5792433d28dedf30e092565151f531c6e28 introduced
docs/svc100_din_evt_r3/READ-ME-FIRST-R3.md and the original R3 review
measurements. Its commit title explicitly identifies the R3 review package.
It is the completed R3 milestone, not intermediate 4a20677. Previously
executed native_identity.py comparison: 103/103, no additions or removals,
four layers. No fabrication approval is implied by that reference.

Fresh native KiCad schematic XML export: fresh.net. strict_netlist.py gives
127 schematic groups, 127 PCB groups, no groups exclusive to either side,
no named-net mismatches. Seventeen singleton no-connect groups are represented
by matching physical pads with empty net assignments, accepted only when the
fresh XML node explicitly carries no_connect. This is net assignment parity,
not proof of routed electrical continuity (185 missing links remain).

Three actual R12 placement candidates were generated and refilled/saved/DRC
checked with native KiCad 10.0.4 under /tmp/svc100-r12-candidates.
Candidate generator: ../r12_candidates.py. Canonical PCB unchanged.
Scope: R12 translation and a PSU_SENSE stub only; all existing copper retained.

| Candidate | Offset mm | Native rejection |
|---|---|---|
| west | -0.6, 0 | R12.1 shorts two existing +5V tracks; mask bridges |
| south | 0, +0.7 | R12.1 shorts +5V via/track; R12.2 clearance and hole clearance failures |
| north | 0, -0.7 | +5V track short; R12/J6 courtyard overlap; mask bridges |

All retain 185 missing links and the existing D20.2 starved thermal.
All three are rejected. Moving R12 alone by these offsets is inadequate.
The copies lack the project-relative footprint library, producing 199
lib_footprint_issues warnings; these do not establish canonical library
regression. Future disposable checks must carry fp-lib-table and svc_din.pretty.

Next bounded investigation: jointly relocate R12 and reroute the enclosing
+5V path, keeping the J6 courtyard fixed. Check actual current branches and
preserve supply width; do not adopt the three rejected copies. No architectural
impossibility or owner decision is established. M4.6–M8 remain incomplete.
Fabrication and 230 VAC energization: NO-GO.
