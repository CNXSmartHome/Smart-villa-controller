# RD-97 reference design matrix — ongoing engineering

Fabrication and 230 VAC energization remain **NO-GO**. Reference products are not safety certification evidence. All SVC geometry is original; no third-party copper or footprint geometry has been imported.

Exact repository commits, selected board paths, native KiCad geometry inventory, component coordinates, track-width distributions and via dimensions are in [reference-manifest.json](rd97/reference-manifest.json). Sources were cloned separately under `/tmp/svc100-rd97-references`. Native KiCad loaded four real PCB files; geometry renders were visually inspected. Width/via observations below describe those files, not requirements for SVC-100.

| Source | Observed geometry / placement | Applicable pattern | Exclusions / license |
|---|---|---|---|
| [OLIMEX ESP32-EVB](https://github.com/OLIMEX/ESP32-EVB), REV-L | Two layers, 170 footprints. Dense logic region separate from relay contact region; CH340X at board edge. Signal widths include 0.203/0.254 mm; vias include 0.45/0.30 and 0.90/0.60 mm. | Cluster USB interface near connector; preserve distinct load and logic regions. | Two-layer return paths and integrated Ethernet implementation cannot substitute for SVC four-layer/module rules. Repository LICENSE is Apache-2.0; confirm hardware file scope before any reuse. |
| [eumesmo V6](https://github.com/thermseekr/eumesmo-io-24v16ch) | Four layers, 336 footprints. Repeated I/O cells arranged along connector banks, central logic; ESP32-WROOM-32UE and CH340K. Common vias 0.60/0.30 mm. | Keep protection/filter components with their connector channel; align repeated input blocks to reduce crossing. | CC-BY-NC-4.0 prohibits commercial reuse without permission; observation only. Different I/O architecture and loads. |
| [ESP32 Relay Controller](https://github.com/pasachan/ESP-32-RELAY-CONTROLLER) | Two layers, 106 footprints. Relays in regular banks; CH340C near lower logic edge, MAX3485 near upper connector edge. Signal 0.2 mm, power widths up to 3 mm. | Separate RS485 connector/protection/transceiver path from relay current paths; compact USB block. | CERN-OHL-P-2.0. No geometry copied; mains clearances and 3 mm width are not adopted as ratings. |
| [AnthC](https://github.com/Anthilla/AnthC) | Four layers, 211 footprints, 0.25/0.5 mm tracks, 0.60/0.30 mm vias. Connector banks at perimeter, ESP32-S3 central, SP3485 in interface region. | Connector-facing interface placement with clear fan-out corridors; local decoupling and ground via access. | CERN-OHL-W-2.0. Reciprocal obligations require review before reuse. No circuit or geometry imported. |
| [Industrial IoT design](https://github.com/dharineeshmv3/4layer_industrial_IOT_PCB_design) | PDF exports available; native KiCad board not found. | Supplemental visual reference only, pending detailed PDF inspection. | No license found. No transferable dimension or layout claim established. |

Manufacturer references take precedence over generic controller arrangements:

* [AP63203 datasheet, Figure 25](https://www.diodes.com/datasheet/download/AP63200-AP63201-AP63203-AP63205.pdf) and [EVM guide](https://www.diodes.com/assets/Evaluation-Boards/AP63203WU-EVM-User-Guide.pdf): compact bootstrap and switching paths, local input capacitor, ground thermal paths and quiet feedback. SVC candidate A moves C4 beside U1, but native DRC rejects its collision with ETH_MISO and L1 courtyard. This proves buck and SPI corridor need joint recovery; it is not an accepted placement. Manufacturer copper/thermal recommendations do not authorize changing SVC's approved stack-up.
* [Espressif layout guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/pcb-layout-design.html): continuous ground reference and short supply/decoupling paths. Apply to the installed module variant and its keepouts; do not substitute another module's antenna pattern.
* [WIZ850io](https://docs.wiznet.io/Product/ioModule/WIZ850io) and [WIZnet hardware guide](https://docs.wiznet.io/Design-Guide/hardware_design_guide): preserve modular Ethernet; main-board SPI and module supply/return are the relevant paths. Do not transplant bare PHY/magnetics routing. Initial SPI validation remains 8 MHz.

Commercial sources requested: [Waveshare](https://www.waveshare.com/wiki/ESP32-S3-Relay-6CH), [KinCony](https://www.kincony.com/document), [HomeMaster](https://devices.esphome.io/devices/homemaster-miniplc/) and [Shelly teardown](https://karlquinsland.com/shelly-pro-4pm-teardown/). These are contextual references; no verified PCB dimensions, copper current ratings or safety approvals were derived. Waveshare initial web retrieval failed. Detailed commercial comparison remains open.

## Placement alternatives and routing status

A: retain M4.5 component placement, complete bounded DI1 block routing and recover C24 ground. Five DI1 nets close; native missing links drop 185 to 174 with original D20.2 thermal remaining. No components moved. Detailed evidence is under `rd97/di1`. This is an intermediate routing checkpoint, not M7 completion.

B: reference-inspired compact buck trial on a disposable M4.5 copy. Only C4 placement and BST/SW copper changed. Native DRC rejects three shorts, one clearance, one courtyard and one mask issue in addition to baseline D20.2. Full SELV replacement floorplan has not yet been evaluated. The rejected trial is not promoted or committed as a board.

Critical work remains: jointly clear buck/SPI corridor, recover PSU_OK/PSU_SENSE without regressions, USB/UART and thermal repair, remaining power, relay/watchdog, RS485 and remaining inputs. Reference analysis does not close these milestones or the final review archive.
