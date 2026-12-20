# RD-168 — F4 relay insulation: package for an independent assessor

**Decision requested from an independent assessor before any fabrication.** Nothing in this package is a PASS.
- Relay kept: **Omron G5NB-1A4-EL-HA DC5** (K1–K4).
- No change to G6RN.
- No reduction of any insulation requirement.

## 1. Part identity (from the BOM and the Omron catalogue)

| Item | Value | Source |
|---|---|---|
| MPN | G5NB-1A4-EL-HA DC5 (K1–K4, schematic sheet 02_RELAYS) | R7E BOM export |
| Model code | 1A = SPST-NO; **4 = fully sealed**; EL = 7 A series; HA = IEC/EN 60335-1 glow-wire version; DC5 = 5 V coil | Omron G5NB-EL datasheet Cat. No. K270-E1-05, ordering table ("Fully Sealed G5NB-1A4-EL-HA") |
| Approvals | UL Recognized E41515; CSA LR31928; EN/IEC VDE certificate **137575** | same datasheet |
| Insulation coil ↔ contacts | Reinforced; creepage 6.0 mm / clearance 6.0 mm; material group IIIa; rated insulation voltage 250 V; PD 3; OVC III; RT III | datasheet "Other data" |
| Dielectric strength | 4,000 VAC 1 min coil ↔ contacts; 750 VAC between open contacts | datasheet |
| Impulse | 10 kV (1.2/50 µs) coil ↔ contacts | datasheet |
| Housing | UL94 V-0; PTI ≥ 250 V; GWT 750 °C / GWFI 850 °C (HA) | datasheet |
| Note on enclosure type | The older G5NB (non-EL) catalogue rates **sealed** types "PD2 / reinforced" and flux-protection types "PD3 / basic". The EL datasheet lists PD3 / reinforced without that split. **Which pollution degree the reinforced rating applies to must be read from the VDE certificate.** | Omron G5NB catalogue (J143-E1); G5NB-EL catalogue |

## 2. Evidence status

| Document | Status |
|---|---|
| Omron G5NB-EL datasheet K270-E1-05 | available (public) |
| VDE certificate 137575: scope, standard edition (EN 61810-1 / EN 60335-1 / EN 61010-1), conditions, model list | **NOT retrieved.** VDE certificates are published only in the VDE online database, and the text was not available to this work. Request text prepared: `OMRON-VDE-137575-REQUEST.txt` (not sent) |
| UL E41515 conditions of acceptability | **NOT retrieved** |
| Relay internal construction (contact-to-case distances) | not published; **not credited** |

## 3. Insulation coordination matrix

The full matrix is `R7E_insulation_coordination_matrix.csv`.
- **Project requirement** (RD-27, unchanged): reinforced MAINS ↔ SELV is 5.5 mm clearance and 6.4 mm creepage at OVC III, PD2 and material group IIIa, with a layout rule of 8.5 mm. The main candidate standard is IEC 60730-1.
- **CAD** values are from the R7E PCB and the R7E CAD assembly (RD-167).
- **Rating** values are the manufacturer's.

| # | Insulation path | Required | Provided | Evidence type | Status |
|---|---|---|---|---|---|
| M1 | MAINS copper ↔ SELV copper, all 6 layers, incl. zone fills | reinforced; layout 8.5 mm | ≥ 8.500 mm on every layer; no SELV inside MAINS_ISO; NPTH ≥ 9.007 mm | CAD (iso_check) | PASS-SCREEN (CAD only) |
| M2 | K1–K4 coil ↔ contacts, inside the relay | reinforced 5.5 / 6.4 mm | 6.0 / 6.0 mm, 4 kV, 10 kV impulse (manufacturer) | component rating | **ASSESSOR DECISION**: creepage 6.0 < 6.4 mm project value; acceptance of a certified component under its own standard |
| M3 | K1–K4 coil pads ↔ contact pads on the PCB | reinforced; 8.5 mm layout | ≥ 8.5 mm (part of M1) | CAD | PASS-SCREEN |
| M4 | K1–K4 contacts ↔ outside of the relay case ↔ off-board SELV parts (J6, HMI harness, U2, U.FL cable) | reinforced | not rated by Omron; air distance only (RD-167) | CAD | **ASSESSOR DECISION** (see RD-167 per-item table) |
| M5 | PS1 IRM-10-5 input ↔ output | reinforced | Class II module; certified to IEC/UL/EN 62368-1 (Mean Well spec sheet) | component rating | **ASSESSOR DECISION**: 62368-1 assumes OVC II mains; the product targets OVC III (DIN unit in a consumer unit). Needs an argument via RV1 (TMOV 300 VAC) or an OVC III-rated module |
| M6 | PS1 input pads ↔ output pads on the PCB | reinforced; 8.5 mm | ≥ 8.5 mm (part of M1) | CAD | PASS-SCREEN |
| M7 | J1 MAINS terminal ↔ J2/J3 SELV terminals (field wiring) | segregation of field wiring | opposite board edges (≈ 75 mm); separate cover windows | CAD | PASS-SCREEN; wiring segregation in the installation instructions — OPEN |
| M8 | MAINS parts ↔ accessible enclosure surface, vents, terminal windows | reinforced / test finger IP20 | not measured with a test probe | — | **PHYSICAL TEST REQUIRED** |
| M9 | Accessible SELV ports (USB-C, RJ45, RS-485, DI) ↔ MAINS | reinforced | through M1 + M5; RJ45 module 15.48 mm from the K4 contact half | CAD + component | depends on M2, M5 |
| M10 | Screws (screw1–3) ↔ MAINS | reinforced (accessible metal) | screw1 9.21 mm to F2 body; screw2 5.25 mm to the PS1 case (27.48 mm to the PS1 input half); screw3 39.9 mm | CAD | screw2: **ASSESSOR DECISION** (Class II module case credit) |
| M11 | Materials near MAINS (GWT for parts carrying > 0.2 A) | GWT 750 °C (IEC 60730-1 / 60335-1, unattended) | relays GWT 750 / GWFI 850; terminal blocks, fuse holders, enclosure material: not documented | — | OPEN; EVT enclosure is a 3D print, not final material |
| M12 | Electric strength of the finished unit | e.g. 3,000 VAC (reinforced, standard dependent) | none | — | **PHYSICAL TEST REQUIRED** |

## 4. Questions for the assessor

1. Is G5NB-1A4-EL-HA acceptable as a certified component for reinforced insulation in this product (coil 5 V SELV ↔ contacts 230 VAC), with 6.0 mm creepage against the project's 6.4 mm? Which edition of the relay standard does certificate 137575 cite?
2. Which pollution degree applies inside the closed DIN enclosure, PD2 or PD3? Does the sealed (RT III) construction change it?
3. Off-board SELV parts at the coil end of the relays (J6, HMI harness, U2, U.FL cable; see RD-167): can the relay case be credited, or must the distance be measured to the contact terminals, or is a barrier needed?
4. PS1 is certified to 62368-1 only. Is it accepted at OVC III with RV1 in front of it?
5. Does the assessor want a physical HV test plan from us before giving the F4 decision?

**Until the assessor answers: fabrication NO-GO, 230 VAC NO-GO.**
