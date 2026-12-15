# SVC-100 DIN EVT-R3 — Routing trial, NOT FOR FABRICATION

Based on supplied EVT-R2 ZIP. Original R2 canonical Main and HMI PCB files are byte-identical to the upload. This package adds separate engineering trial boards, not a production revision. Do not update the original schematics from these trial boards or generate fabrication outputs.

## Open these trial boards in KiCad 10
- `hardware/kicad/svc100_din_main_evt/SVC100_R3_OUTER_LAYER_TRIAL.kicad_pcb`
- `hardware/kicad/svc100_din_hmi_evt/SVC100_R3_HMI_ROUTING_TRIAL.kicad_pcb`

Matching project files and main custom rules are copied from R2. Original R2 docs and DRC reports are historical, not R3 evidence. Do not confuse the old route draft with these files.

## Work completed and independent model checks
- Main: removed four DNP MOV footprints RV2-RV5 in trial only; retained RV1 and all other footprint blocks unchanged. Replaced prior mains tracks with 104 outer-layer segments (F 50, B 54) and 4 through vias. Rebuilt MAINS_ISO keepout. All nine mains nets are connected in a separate geometry graph. Projected mains-to-SELV clearance approximation 8.70054 mm (K3.13 to R60.1); minimum same-layer different mains clearance approximation 3.28531 mm (OUT1 track to J1.3 OUT2), below 3.3 mm internal routing target but above prior proposed 3.2 mm rule. Minimum mains-to-NPTH hole-edge distance approximation 9.00912 mm; screw-head/washer geometry not checked. No inner-layer tracks, but through vias and component pins remain. No copper zone fill or KiCad DRC run.
- HMI: routed 16/16 nets, 196 segments and 17 vias, with existing component placement unchanged. Geometry connectivity check gives one connected group for each net. Approximate minimum different-net copper clearance 0.400 mm. Minimum via center spacing 1.6 mm. Existing ground zone is unfilled. Routing is an automated trial, not hand-optimized or verified by KiCad.
- Main SELV routing is NOT completed. No claim of full-board electrical connectivity. No fabrication release, mains operation, or compliance approval.

## Reproduce
From `hardware/kicad/svc100_din_main_evt/layout_scripts/`, with Python, NumPy, SciPy and Shapely:
```
python route_mains_r3_projected.py
python write_r3_trial.py
python assemble_r3_trial.py
python audit_r3_trial.py
python route_hmi_trial.py
python audit_hmi_trial.py
```
The original routing script referred to stale layout_scripts/main.net missing D39; the new trial uses the current parent Main XML netlist. The intermediate writer output is not the trial PCB; the assembly script preserves original placed footprints other than the four DNP MOVs. The scripts use conservative geometric approximations (rectangular pad envelopes, circular copper buffers), not the native KiCad geometry engine. They do not check every DRC constraint, trace width/current capability, via annular rings, actual solder mask, creepage, or compliance.

## Next gates
1. Confirm exact external coil suppression design before removing RV2-RV5 from schematic/netlist/BOM. Until then this is a deliberate schematic/PCB mismatch, not a release candidate.
2. Qualified safety reviewer to approve SD-2A and review SD-1/SD-6. Verify 3.285 mm local gap against design and manufacturing tolerances; verify screw heads/washers, solid insulation around plated holes, and all-layer keepouts. 
3. Main SELV: critical manual routing (buck, W5500/crystal, USB, RS485, relay, inputs), then low-speed routing. Obtain actual stack-up/impedance constraints.
4. HMI: native KiCad DRC, zone fill, optimize track paths/vias and inspect mechanical interference.
5. Both: rerun native ERC/DRC and connectivity, fill zones, complete DFM and independent safety review. No Gerbers or fabrication order included.

No KiCad CLI/pcbnew available in execution environment. Original project not committed or modified remotely. Trial-only files and reports are separate from original R2.
