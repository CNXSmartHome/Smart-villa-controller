# SVC-100 DIN EVT - updated safety blockers (RD-24)

Nothing in this file is a safety approval. 230 VAC operation, PCB fabrication and production remain **NO-GO** until the independent approvals listed in RELEASE_GATES.md exist.

## SD-2 split (RD-24)
| ID | Content | Needed before | Status |
|---|---|---|---|
| **SD-2A** | Product standard and safety **design** requirements: applicable standard, insulation classes, OVC, pollution degree, material group, working voltage, required part ratings (relay coil/contact, PSU), terminal and enclosure requirements | **final PCB routing** | **OPEN** - candidates below, decision by the independent safety reviewer |
| **SD-2B** | Physical compliance: dielectric/impulse tests, temperature rise, abnormal/fault tests, glow-wire / material evidence, marking and instructions, lab report | production | **OPEN** (not started; needs prototypes and an approved lab) |
| SD-1 | Fuse / MOV coordination evidence (F1/F2, RV1-RV5) | stage 5 (mains validation) | **OPEN** |
| SD-6 | Contactor coil data (VA, inrush) for the relay outputs (CHINT request NOT SENT - Gmail draft waiting for the user's approval) | stage 5 | **OPEN** |

## SD-2A candidate standards (for the reviewer's decision)
| Candidate | Why it might apply | Note |
|---|---|---|
| EN IEC 60669-2-1 (electronic control devices for household and similar fixed installations) | its scope covers electronic switches and HBES/BACS switches; SVC-100 is a fixed-installation DIN-rail device switching installation loads (contactor coils) | the same scope text excludes devices built into appliances that fall under IEC 60730 |
| IEC 60730-1 (automatic electrical controls) | applies to controls for household equipment and to building-automation controls within ISO 16484 | room-controller function (presence, heating/cooling logic) fits this description |
| IEC 60664-1 (insulation coordination) | horizontal basis used by both for clearance/creepage | basis of the current 5.5 / 6.4 mm numbers |
Thai market: the corresponding TIS / national deviations are not researched yet (SD-2A item).

## Can the open safety decisions force footprint or architecture changes? (RD-24 assessment)
| Open decision | Possible outcome | Effect on the layout | Risk |
|---|---|---|---|
| OVC III -> IV, or higher impulse level | reinforced clearance 5.5 mm -> 8.0 mm (IEC 60664-1 table, next impulse step) | layout rule 8.5 mm already covers 8.0 mm, margin only 0.5 mm | low (placement survives) |
| Pollution degree 3 or material group IIIb | reinforced creepage 6.4 mm -> up to about 8 mm at 250 V | within 8.5 mm; slots may be needed at J1 between L/N/COM if the F2 3.2 mm functional values grow | medium |
| Relay coil-to-contact must be reinforced (SELV coil) | Omron G5NB coil/contact rating must meet it; if not, another relay = **new footprint** | relay row K1-K4 and MAINS_ISO boundary change | **high** - Omron insulation data to be read (D) before final routing |
| PS1 (MEAN WELL IRM-10) OVC/insulation class vs the installation location | if the certificate does not cover the required OVC, a different PSU = **new footprint** | PS1 area, F1, RV1 | **high** - read the IRM-10 certificate / datasheet (D) |
| SD-1 coordination result | other fuse rating/body or MOV size | F1/F2/RV1-RV5 footprints and MAINS routing | medium |
| SD-6 coil inrush | relay contact rating insufficient -> relay change | same as relay row | medium |
| Optos U11-U15 | SELV-to-SELV only (field inputs are SELV); no mains insulation role | none | low |
**Conclusion (C):** two items (relay coil/contact insulation and PSU OVC rating) can change footprints. Final routing should wait for SD-2A; placement and MAINS routing done here may need a local redo in the relay/PSU area.

## Custom DRC rules (RD-24)
Validated on the dedicated test board (18/18), see DRC-TESTBOARD-REPORT.md. The rules encode the EVT assumptions; they do not establish the requirement.
