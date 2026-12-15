# SVC-100 DIN EVT-R4 — modular Ethernet engineering trial

**NOT FOR FABRICATION OR 230 VAC.** Derived from EVT-R3 commit e376d5792433d28dedf30e092565151f531c6e28. Original ZIP unchanged. This is an edited KiCad schematic and placement candidate, not a routed or native-validated design.

## Open
- `svc100_din_main_evt/svc100_din_main_evt.kicad_pro`: 4-layer main candidate and regenerated schematic.
- `svc100_din_main_evt/R4_2L_FEASIBILITY_ONLY.kicad_pcb`: alternative 2-layer placement, not routing feasibility proof. Use a separate copy of the main project and DRC rules; do not overwrite the 4-layer board.
- `svc100_din_r1_3/`: master schematic generator, schematic and BOM. Folder name retained for compatibility.
- `svc100_din_hmi_evt/`: retained R3 routed HMI board, regenerated schematic. Native UUID relink needed.
- `EXPECTED-PIN-NETS.csv`: generator-derived connectivity, NOT native KiCad export.
- `AUDIT.txt`: reproducible static checks on source-derived connectivity and retained PCB blocks. `GENERATOR-LOG.txt` predates D39 BOM contingency correction; use BOM CSV for population intent.

## Changes
Remove 33 LAN-sheet footprints; add 9 footprints including J9, U17, C60–C62, R121–R123, R132. 232 -> 208 master components including test points; main 217 -> 193. Main board retains all non-LAN footprint blocks, 99 mains segments and 4 mains vias unchanged, all prior SELV tracks removed deliberately to restart placement/routing cleanly, all filled polygons cleared. Mains keep-out zone definitions retained (inner layers removed from 2-layer trial). Existing HMI PCB byte-identical. All common LAN connector/switch components populated in both WiFi and LAN SKUs; the module is a separate optional assembly, not yet a released PCB/BOM. D39 remains DNP. No new GPIO assignments.

## Electrical concept and blockers
U17 TPS22918DBVR: VIN +3V3, GND, ON PSU_SENSE, CT 1 nF (candidate), QOD connected to VOUT, VOUT LAN_3V3. TI pin numbering checked against SLVSD76C p3. PSU_SENSE is the existing divider; check ON leakage/threshold/loading, startup, brownout and USB transitions. Switch is NOT a current limiter and does not prevent SPI signal backfeed. Module-side partial-power-down isolation with proven Ioff, or equivalent validated design, is REQUIRED before connection/EVT; firmware high-Z alone is not a guaranteed hardware isolation mechanism. Verify peak loads, CT/inrush, discharge time, supply droop, thermal, ESD and module shield/ground design. 300 mA proposed LAN allocation, not a measured limit. R123 now populated in both SKUs, ROM boot UART suppressed in both. Pullups CS/INT are switched rail referenced. No dedicated detection GPIO: reserved pins NC; firmware may probe only when PSU valid and qualified module present. No hot-plug.

J9 is a generic 2x8 2.54 mm footprint placeholder, NOT a verified keyed connector. Select exact keyed connector MPN and land pattern, confirm height, RJ45 opening, module mounting, antenna keepout, module overhang, screw/washer clearances and all-layer mains insulation. Do not plug USR-ES1 or WIZ850io directly into J9: adapter required; module-specific pinout must be checked on exact purchased part. WIZ850io reference mapping included, but not an adapter schematic/PCB. Image seller's USR-ES1 exact revision not verified.

## Native KiCad handoff
1. Open in KiCad 10.0.4 or compatible; confirm parse, regenerate native XML netlists, compare against EXPECTED-PIN-NETS.csv. Exclude automatic no-connect nets. Relink footprints by reference (generator recreates UUID paths); preserve approved MAINS coordinates/tracks and HMI. Check new footprint pad names, orientation, courtyards and selected manufacturer land pattern.
2. Complete load switch and module isolation design, exact connector, module adapter, mechanical fit, firmware and power budget before powered tests.
3. Run ERC and native DRC; refill zones. Check unchanged MAINS routing and rule coverage including floating metal; no clearance reductions. R3 DRC no longer applies. Validate 2-layer stack-up and rules separately; compare routing feasibility and continuous return paths. Retain 4 layers if 2 layers cannot meet criteria.
4. Route all SELV, check critical loops, thermals, copper islands, and no unresolved connections; HMI DRC recheck.
5. Keep SD-1, SD-2A/B, SD-6, external coil suppression, input protection EVT, DFM and manufacturing stack-up OPEN. No manufacturing files generated. No fabrication, mains operation or production approval.

References: https://www.ti.com/lit/ds/symlink/tps22918.pdf ; https://docs.wiznet.io/Product/ioModule/WIZ850io .
