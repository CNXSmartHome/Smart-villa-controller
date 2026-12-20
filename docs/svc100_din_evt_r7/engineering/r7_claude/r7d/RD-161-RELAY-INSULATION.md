# RD-161: relay insulation (F4), MPN confirmation, gap analysis, alternatives

**BOM change in R7D: none.** This is a study only.

## 1. MPN from the BOM (schematic `sheets/02_RELAYS.kicad_sch`, fresh BOM export `R7D_BOM_main.csv`)

| Ref | Value | MPN field |
|---|---|---|
| K1, K2, K3, K4 | G5NB-1A4-EL-HA DC5 | **Omron G5NB-1A4-EL-HA DC5** |

All four are the same MPN.

The model code breaks down as:
- `1A` = SPST-NO;
- `4` = fully sealed;
- `EL` = slim 7 A series;
- `HA` = IEC/EN 60335-1 fire-resistance version;
- DC5 = 5 V coil.

## 2. Manufacturer data for the actual model
Source: Omron G5NB-EL datasheet, Cat. No. K270-E1-05, plus distributor copies of the same catalogue. Values are as published, not measured.

| Item | Omron value (G5NB-EL series / -HA) |
|---|---|
| Approvals | UL Recognized E41515; CSA LR31928; EN/IEC, VDE certified, certificate **137575**; IEC/EN 60335-1 conformity (-HA) |
| Type of insulation, coil ↔ contacts | **Reinforced** |
| Type of insulation, open contacts | Micro-disconnection |
| Creepage / clearance, coil ↔ contacts | **6.0 mm / 6.0 mm** |
| Insulation material group | IIIa |
| Rated insulation voltage / rated voltage system | 250 V / 250 V |
| Pollution degree / overvoltage category (catalogue "other data") | PD 3 / OVC III |
| Category of protection (IEC 61810-1) | RT III (sealed) |
| Dielectric strength coil ↔ contacts | 4,000 VAC 1 min |
| Impulse withstand coil ↔ contacts | 10 kV (1.2/50 µs) |
| Housing | UL94 V-0; GWT 750 °C / GWFI 850 °C (-HA); PTI 250 V |
| Ambient | −40…+85 °C |

**Not stated by Omron, and therefore NOT credited:**
- insulation between the contact circuit and the **outside surface of the housing**;
- the internal position of the contact parts relative to the housing walls.

The VDE certificate 137575 text itself (scope, standard edition, conditions of acceptability) has **not** been retrieved. It must be obtained before an assessor can rely on it. **OPEN.**

## 3. Gap analysis vs. the project requirement
**Project requirement** (`svc100_din_main_evt.kicad_dru`, RD-27):
- reinforced MAINS → SELV: **5.5 mm clearance / 6.4 mm creepage** at OVC III, PD2, material group IIIa;
- layout rule 8.5 mm;
- IEC 60730-1 is the primary candidate standard.

| Parameter | Project | G5NB-1A4-EL-HA (rated) | Gap |
|---|---|---|---|
| Clearance coil ↔ contacts (reinforced) | ≥ 5.5 mm | 6.0 mm | **+0.5 mm** (meets) |
| Creepage coil ↔ contacts (reinforced) | ≥ 6.4 mm | 6.0 mm | **−0.4 mm** (does not meet the project figure) |
| Impulse withstand (reinforced, OVC III 230 V → 6 kV) | 6 kV | 10 kV | meets |
| Dielectric strength (reinforced, typical 3–4 kV) | to be fixed by the final standard | 4 kV | meets typical values; confirm against the final standard |
| Pollution degree | 2 (product) | rated reinforced for sealed type | consistent |
| Material group | IIIa | IIIa | equal |
| Insulation contacts → housing exterior | needed for off-board SELV parts (RD-160) | not rated | **not available**; handled by distance (RD-160 T2) |
| Glow-wire (unattended appliance) | per final standard | GWT 750 / GWFI 850 | likely meets; confirm |

**Reading of the gap.**
- The relay's coil–contact insulation is rated reinforced by its own approval (IEC 61810-1 / VDE).
- The open question is whether the final product standard allows a certified component's internal 6.0 mm creepage to be accepted, in place of the product's own 6.4 mm figure. Typically a certified component is evaluated under its own standard when used within its ratings, but that is the **assessor's decision**.
- If not accepted, the relay must change.

## 4. Alternatives studied (no BOM change)

| Candidate | Published insulation | Size L × W × H (mm) | Fit in the K1–K4 row (G5NB 20.5 × 7.2 × 15.3, 10 mm pitch) |
|---|---|---|---|
| Omron **G6RN** (fully sealed) | **8 mm creepage and clearance**, VDE | ≈ 28.5 × 10 × 15 | +8 mm length, +2.8 mm width: needs a relay-row re-layout (MAINS copper change, NOT authorised without review) |
| Omron **G5RL** | 8 mm creepage coil ↔ contacts, 10 kV | ≈ 29 × 12.7 × 15.7 | larger still; same issue |
| TE / Schrack **SNR** slimline | 8 mm creepage coil ↔ contacts | slim, 5 mm class | footprint different; check current rating and approvals |
| Omron **G6DN** | EN 61010 reinforced, CTI 600, 300 V rated insulation | 20 × 5.08 × 12.5 | smaller; creepage figure not found; 5 A |

**Recommendation:**
1. Ask the assessor first whether G5NB-1A4-EL-HA is acceptable as a certified component (gap −0.4 mm creepage).
2. Only if not, open a MAINS re-layout task for a ≥ 8 mm relay (G6RN class). That needs engineering review, because MAINS copper would change.
3. Obtain the VDE 137575 certificate and the UL E41515 conditions of acceptability.
