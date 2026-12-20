# RD-162: antenna selection (EVT-R7D)

**GW.15.2113 remains on HOLD**: Taoglas' written confirmation of its peak gain has not been received, and the inquiry has not been sent.

## 1. Module identity (U2)

| Check | Evidence | Result |
|---|---|---|
| Schematic MPN | `03_MCU_USB.kicad_sch`: Value `ESP32-WROOM-32UE-N4`, MPN `Espressif ESP32-WROOM-32UE-N4`; footprint `svc_din:ESP32-WROOM-32UE` | confirmed |
| FCC ID | **2AC7Z-ESPWROOM32UE**. Grantee Espressif Systems (Shanghai); model ESPWROOM32UE; original grants 2020-05-07; **Class II permissive change 2022-01-25, "add a new antenna"** | ID matches the module family |
| 4 MB (N4) variant covered? | The 2022 C2PC user manual lists ESP32-WROOM-32UE with **4 MB flash** as the standard part (8/16 MB on custom order). The grant page lists no N4/N8/N16 codes. | N4 = the 4 MB standard part (inference from the manual table; the ordering code is not printed in the grant) |
| OEM label wording | "Contains FCC ID: 2AC7Z-ESPWROOM32UE"; "Contains IC: 21098-ESPWROOMUE" | for FCC/IC markets only; Thailand uses its own SDoC |

## 2. Reference antennas from Espressif (three documents, three statements)

| Document | Antenna stated | Peak gain |
|---|---|---|
| FCC user manual 2020 (ID 4715319) | dipole, IPEX connector | 2.33 dBi |
| FCC C2PC user manual 2022 (ID 5646509) | **PIFA, IPEX connector** | **4 dBi** |
| Datasheet v2.1 (2026-08-05) §10.2 | first-generation **monopole**, material code TFPD05H08750011 | ≤ 2.33 dBi recommended |

- The FCC grant condition is that only the tested antenna(s), or similar ones of equal or lower gain, may be used.
- A third-party antenna therefore stays inside the module grant only if it is of the **same type** and has **≤ the gain** of a tested antenna:
  - dipole ≤ 2.33 dBi; or
  - PIFA ≤ 4 dBi.
- **Thailand (NBTC SDoC) needs a full RF test report on the product anyway** (RD-164), so the grant condition matters for FCC/CE reuse rather than for Thailand.

## 3. CAD alternatives without an external SMA connector (gen_case_evt_r7d.py)

| Variant | Construction | Accessible metal | Model result (R7D) |
|---|---|---|---|
| **SMA** (R7C) | SMA bulkhead on the −Y wall + PA66 boot + clip + external dipole | SMA jack + antenna connector | see `eval_r7d_T2_SMA.json` |
| **PIGTAIL** | IPEX whip (Espressif TFPD-type, 100 mm) through a TPE grommet in the nose face; radiator lies on the nose face | **none** | see `eval_r7d_T2_PIGTAIL.json`. The radiator sits on the front face outside the consumer-unit cover. Mechanically fragile; it covers the front label area. |
| **FPC** (preferred for trial) | Molex **146153-0100** flexible antenna (34.9 × 9 × 0.1 mm, 100 mm U.FL cable) bonded under the nose front face, between moulded locating ribs | **none** | see `eval_r7d_T2_FPC.json` |

## 4. Cost and RF suitability (desk comparison; prices are distributor list prices seen 2026-12-20, single to 100 pcs, indicative only)

| Item | SMA + GW.11.A113 | SMA + GW.15.2113 (HOLD) | PIGTAIL (Espressif TFPD-type) | FPC Molex 146153-0100 |
|---|---|---|---|---|
| Antenna | GW.11.A113: price not retrieved (GW.15 class ≈ £2.5–3.2) | ≈ £2.5–3.2 | unknown (supply route via Espressif not confirmed) | ≈ US$1.3 |
| Cable | U.FL → SMA bulkhead 100 mm, e.g. Taoglas CAB.719 ≈ €2.8–3.9 or CAB.G11 ≈ £1.3–2.0 | same | integral | integral (100 mm) |
| Extra parts | PA66 boot + clip (moulded) | same | grommet | 2 locating ribs (moulded) |
| **Indicative BOM** | **≈ US$5–8** | ≈ US$5–8 | low, unknown | **≈ US$1.3–2** |
| Type / gain vs grant | dipole 2.3 dBi ≤ 2.33: **inside** the 2020 grant (once gain is confirmed) | inside only if 2 dBi is confirmed | monopole per datasheet; matches the certification antenna | **balanced dipole, 3.0 dBi peak at 2.4 GHz > 2.33**: **outside** the dipole condition → extra FCC/CE testing (C2PC or a new grant). Thailand SDoC unaffected (full product test). |
| Radiator position in a consumer unit | outside the enclosure wall, but **inside the CU** behind the cover (metal CU → poor) | same | outside the CU cover (nose face) | **in the nose, which protrudes through the CU cover**: good, if the CU cover plate stays below the face |
| Near-field environment | free | free | on the face; touchable | 3.7 mm above the HMI PCB edge (worst case): **detuning risk, must be measured** (return loss / TRP in the enclosure) |
| Insulation | SELV metal outside; > 43 mm to MAINS pins | same | no metal | no metal; FPC ≥ 28.6 mm from any MAINS housing |
| Robustness / ESD | SMA is an ESD entry point (contact discharge on the plan) | same | whip exposed | enclosed; ESD via the nose plastic only |

**Recommendation for the trial build (not a BOM freeze):**
1. **Primary:** the FPC variant, for no external metal, lowest cost and the best radiator position. It needs RF verification in the real enclosure (S11 / efficiency) and, for FCC/CE reuse, an assessment of the 3.0 dBi dipole against the module grant.
2. **Fallback:** SMA + **GW.11.A113** once Taoglas confirms ≤ 2.33 dBi in writing. This stays within the 2020 dipole condition.
3. GW.15.2113: **HOLD** (unchanged).
4. PIGTAIL: not recommended (exposed radiator, supply route unknown).

**Not claimed:** RF performance, compliance or certification. All radio results need measurement.
