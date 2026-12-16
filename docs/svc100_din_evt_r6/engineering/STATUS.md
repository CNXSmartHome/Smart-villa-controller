# EVT-R6 engineering execution — incomplete

Fabrication and 230 VAC energization: NO-GO. No release archive exists.

Canonical PCB remains the accepted M4.5 baseline, SHA-256
fd585340c235e7fcc961d4603080ad941e29687e2787f46f6516956b99fdecb2.
Native KiCad 10.0.4 reproduced 185 missing connections and one D20.2
starved thermal; supplemental connectivity reports 78 incomplete nets.
Netlist check passes against the existing native netlist; a fresh schematic
export and strict bidirectional grouping comparison remain to be done.

R3 reference is the completed R3 milestone e376d57, not the intermediate
4a20677 (which contains 105 MAINS objects). Native parser identity against
e376d57 confirms 103/103, zero added/removed, four copper layers.
The legacy regex identity script is formatting-sensitive; use native_identity.py
for an independent comparison including via diameter, drill and layer span.

## Tool recovery

Isolated environment: /tmp/svc100-r6-engineering-venv (Python 3.14).
Dependencies installed: Shapely 2.2.0, numpy 2.5.5, scipy 1.18.1,
Pillow 13.0.0, certifi 2026.11.20. certifi supplied legitimate Mozilla
CA roots; no TLS bypass or system certificate changes were made.
KiCadRoutingTools v0.24.18 source at /tmp/svc100-r6-routing-tools,
commit e63874dfa7dd5845fb3fb1e4b51c823b40d36faf, with its downloaded
macOS arm64 Rust binary. CLI import succeeds. Java launcher exists but
reports no installed runtime; Freerouting JAR alone is not operational.
Native KiCad bundled Python 3.9 imports pcbnew 10.0.4.

Native refill/save/DRC completed on disposable input.kicad_pcb in
/tmp/svc100-r6-trial. Its stricter temporary MAINS keepout intentionally
also flags preserved MAINS copper; this is not a canonical DRC result.
Canonical baseline native report is baseline/native-drc.json.

## Disposable routing experiments

PSU_OK-only routing failed at 0.25 mm track/clearance with 0.6/0.3 vias.
Finer-grid rescue also failed. Placement reachability at R12.1 is PASSABLE
without existing routing and CAGED with routing: local copper changes are
needed, not evidence of an architectural impossibility.

A second power-group experiment permitted +5V rip-up, with 0.8 mm +5V
and +5V_PSU paths and 0.5 mm LAN_3V3. It encountered unresolved power
paths; proposed long 0.25 mm neckdowns were refused with escalation off.
No experimental copper has been imported or accepted.

Tool inspection found automatic reconciliation can broaden rip candidates
despite KICAD_RIP_PREEXISTING=0. Further scoped runs must also set
KICAD_RECONCILE_RIP_ESCALATION=0 and explicitly protect unrelated nets.
Do not trust exit code zero as routing completion: PSU_OK stayed open.
The tool does not model all custom reinforced clearance/creepage rules.
Canonical native KiCad checks and exact allowed-net copper diffs remain mandatory.

## Remaining work

M4.6, M4.7, M1, M5, M6, M7, M8 and final package are NOT complete.
Next work: controlled geometric local +5V reroute or R12 passive relocation,
with complete power current-path assessment before adopting trial widths;
then native DRC, insulation, plane and connectivity verification.
No owner decision has yet been demonstrated necessary. The unsuccessful
experiments are not proof that routing cannot be completed.
