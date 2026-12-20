# SVC-100 EVT-R7 — RD-152G to RD-155 (engineering only)

- **Branch:** `hardware/svc100-din-evt-r7-claude`, in worktree `.worktrees/r7-claude`, started from `ba59767`.
- **Baselines:** design `f8b7aa4`, evidence `ba59767`. Canonical stays at `43c4f86`.
- **Not touched:** canonical branch, SVC-200, RoomBus.
- **NO-GO:** PCB fabrication, uploading files off the machine, 230 VAC energisation.
- **Not claimed:** production readiness or safety certification.

## Commits
| Commit | Work | Board |
|---|---|---|
| `0ae060c` | RD-152G footprint review (C62 pad angle) | changed (C62 pads only) |
| `ae51b55` | RD-152H silkscreen cleanup | changed (silkscreen only) — **current design checkpoint** |
| (this commit) | RD-153 / RD-154 / RD-155 reviews, rejected RD-154 trial kept as evidence | **unchanged from `ae51b55`** |

## Checks at every board checkpoint
Native KiCad 10.0.4 after zone refill, plus scripts:

| Check | G1 `0ae060c` | H1 `ae51b55` |
|---|---|---|
| DRC errors | 0 | 0 |
| Unconnected | 0 | 0 |
| Dangling / isolated / starved thermal | 0 / 0 / 0 | 0 / 0 / 0 |
| Silkscreen warnings | 263 | **0** |
| lib_footprint_mismatch (warnings) | 126 | 129 |
| Netlist parity (fresh schematic export) | PASS | PASS |
| iso_check (geometric) | PASS-SCREEN 8.500 mm | PASS-SCREEN 8.500 mm |
| Locked nets / MAINS / zones / footprint placement vs `f8b7aa4` | unchanged | unchanged |
| Track/via copper vs `f8b7aa4` | identical | identical |

The +3 lib_footprint_mismatch warnings at H1 come from the local edits to the J1–J3 pin-1 triangles.

## Summary per RD
- **RD-152G** (`RD-152G/RD-152G-notes.md`):
  - R56.2 solid connection is recorded as an intentional deviation from RD-143.
  - C62 pads were turned 90° relative to the library. Fixed: centres and pin numbers kept, copper/mask/paste now match the library.
  - **C62 has no MPN ("TBD CT capacitor") → escalated.**
  - No B.Cu footprint is at 180°. The "91" footprints are KiCad's normal mirrored storage of bottom-side footprints. All 123 B.Cu footprints match the mirrored library in pads and graphics, including pin-1 and polarity marks.
  - Internal CPL check: 0 mismatches. J5 and U2 have origin offsets the assembler must check.
- **RD-152H** (`RD-152H/RD-152H-notes.md`):
  - 263 silkscreen warnings → 0, by re-placing 124 references (5 at 0.8 mm, none hidden) and moving the J1–J3 pin-1 triangles inside the board edge.
  - No rule was changed.
  - **Finding: the board has no terminal labels, MAINS warning, channel numbers or revision text on silkscreen → escalated** (product marking / safety label).
- **RD-153** (`RD-153/RD-153-notes.md`):
  - The module is an ESP32-WROOM-32UE, **not an S3**.
  - The SPI uses GPIO-matrix pins (IO32/33/35), which limits the ESP32 to about 26.7 MHz with no slave delay.
  - The worst-case budget, including the 74LVC125A and the W5500 t_OV, gives **≤ 20 MHz** full-duplex.
  - The 88 mm MISO adds only 0.6 ns.
  - **The firmware has no SPI clock yet:** the Ethernet bring-up is a TODO.
  - Return-path points: the MISO B.Cu section has only 33 % In4 coverage, and its stitching vias are up to 10 mm away.
- **RD-154** (`RD-154/RD-154-notes.md`):
  - Measured stubs: P 22.1 mm, N 16.0 mm.
  - The flow-through trial worked electrically but placed D20 inside the **enclosure support keep-out** → rejected.
  - No other legal place exists near J5 → **escalated, options (a)/(b)/(c)**. Recommendation: EVT ESD test now, and freeing space at the next layout revision if needed.
- **RD-155** (`RD-155/RD-155-notes.md`):
  - No PCB-antenna keep-out applies (the antenna connector is on the module). GND under the module is 91 %.
  - An RF desense test is proposed for EVT.
  - **The enclosure interference model is from R2 and must be re-run.**
  - **The coax runs 2.0 mm from PS1 (MAINS) → independent insulation review.**
  - Antenna and certification are open points.

## Escalations (need an owner or reviewer decision)
1. C62 MPN.
2. Silkscreen marking content: terminal labels, MAINS warning, channel numbers, revision.
3. RD-154 option (a), (b) or (c).
4. Firmware SPI clock requirement ≤ 20 MHz, or a schematic change to IO_MUX pins for anything faster.
5. Possible MISO series resistor: schematic change.
6. Coax-to-PS1 distance and re-run of the enclosure interference model.
7. Antenna type and RF certification.

Still open from before: the RD-136 deviation (scripted routing), independent insulation and mechanical review, assembly review of the solid-connected THT pins.

---

# EVT-R7 engineering closure (items 1–8)

**Branch:** `hardware/svc100-din-evt-r7-claude`
**Base:** `01994ac`
**Final board:** `svc100_din_main_evt.kicad_pcb` SHA-256 `a3885905122fe4229228fe183090dc6191dc2fa6edacc18dc2346e68ab5d541f`
**Canonical:** `43c4f86`, untouched

| # | Item | Result | Commit | Status |
|---|------|--------|--------|--------|
| 1 | C62 MPN | Murata GRM188R71H102KA01D (1 nF, X7R, 50 V, 0603; meets CT ≥ 16 V rating for TPS22918 VIN = 3V3). Second source GCM188R71H102KA37D. Board land (IPC) is larger than Murata's recommended land; recorded as a deviation and kept for EVT. | `7cfd2a7` | DONE (BOM freeze still needs the land-pattern deviation approved) |
| 2 | Silkscreen | Adds: CNX Smart Solutions, SVC-100 DIN, REV EVT-R7, J1/J2/J3 pin labels, CH1–CH4, USB/HMI/LAN/TERM/BOOT/RTC BAT, MAINS warnings F+B. 18/18 pin labels match the netlist. Silk warnings 0. | `2875c27` | DONE |
| 3 | RD-154 option C | Accepted for EVT only. ESD stub limitation (22.1 / 16.0 mm) and IEC 61000-4-2 plan documented. Option A on failure. | `01e8649` | DONE (doc); test NOT run |
| 4 | SPI clock | Firmware default 10 MHz, hard ceiling 20 MHz (Kconfig range + static assert + clamp). Host tests pass. | `3f1c2bc` | DONE (ESP-IDF build not run in this session) |
| 5 | MISO resistor | Not added; re-open criteria documented. | `01e8649` | DONE |
| 6 | 3D mechanical | Rebuilt; no solid interference. Coax 2.00 mm and SMA 4.25 mm to PS1 body; SELV parts 1.0–1.7 mm to K4/PS1 bodies; gaps < 1 mm (J1, RJ45). | `5ef5957` | **OPEN**: needs insulation review and first-article fit |
| 7 | Antenna / NBTC | Rule: dipole, peak gain ≤ 2.33 dBi. Candidate Taoglas GW.15.2113 (2 dBi per datasheet; web page conflicts). NBTC TS 1035-2562 SDoC; safety report required. | `bc6ffab` | **OPEN**: gain confirmation, module CE conditions, TISI scope |
| 8 | Final checks | See below. | this commit | DONE for desk checks |

## Final checks on board a3885905
- **Native DRC (KiCad 10.0.4, SWIG backend, 2026-12-20):** 0 errors, 0 unconnected, 129 warnings, all `lib_footprint_mismatch`. The warning set is identical to H1/L1.
  - No rule was changed or disabled.
  - Evidence: `closure/FINAL_drc_violations_swig.json`.
  - kicad-cli is not reachable from the analysis VM, so `--schematic-parity` was not re-run in this session.
- **Netlist parity:** PASS vs `sch_rd150.net` and vs `evidence_sch_r7_closure.net`. The only schematic difference is the C62 MPN.
  - Evidence: `closure/L1_parity.txt`, `closure/L1_parity_vs_r7_schematic.txt`.
  - The board has not changed since L1.
- **Insulation screen (iso_check):** PASS-SCREEN at 8.500 mm, copper and board only (`closure/L1_iso_check.txt`).
  - This **is not** insulation compliance.
  - It does not cover component bodies, coax, SMA or the enclosure. Those items are in item 6 and are OPEN.
- **Geometry lockdiff vs `f8b7aa4`:** no copper changes; 202 placements and 11 zones identical (`closure/L1_lockdiff_vs_f8b7aa4.txt`).

**Manufacturing-readiness checklist (desk)**

| Area | Finding |
|---|---|
| C62 land | Deviation vs Murata land; approve or replace before BOM freeze |
| Footprint library | 129 lib mismatches. Not updated ("Update All Footprints" prohibited); needs a footprint-by-footprint review before a fab package |
| Vias | 0.2 mm vias at the module (U2 area); check against the chosen fab's capability |
| CPL | J5 and U2 rotation/offset need confirming against the assembler's library |
| Silkscreen | Text 0.8 mm minimum height; check against the fab's silkscreen minimum |
| Solid-connected THT pins | Assembly review outstanding |
| RD-136 | Deviation (scripted, free-angle routing) awaiting reviewer decision |

## Status (unchanged)
- PCB fabrication: **NO-GO**
- 230 VAC energisation: **NO-GO**
- External design-file upload: **NO-GO**
- Production / production tag: **NO**
- Physical EVT tests: **NOT done**
- Safety / RF certification: **NOT claimed**
- SVC-200 / RoomBus: not modified

---

# EVT-R7C: reviewer corrections (decision of 2026-12-20, "approved for engineering corrections only")

**Checkpoints kept.**
- Everything up to `04bcdf1` (R7 closure) is unchanged.
- R7C commits: `66229dc` (C1+C2), `2f5783b` (C3), `ab1ec62` (C4+C5), `247745b` (C7, PCB), `fb5cb0f` (C6), plus this commit (C8).
- Canonical `43c4f86`, SVC-200 and RoomBus are untouched.

**Board:** `svc100_din_main_evt.kicad_pcb`
- R7: `a3885905…`
- R7C: **`508c0e4adb84db66b847a25b6ffbe0a686047ef2ba1e6b873287f0d2e18b4967`**

| # | Item | Result | Status |
|---|---|---|---|
| C1 | Antenna cable path | SMA moved to the SELV corner (x +31, z 26). PA66 insulating boot, heat-shrink, cover strain-relief clip. Coax → PS1 2.00 → **36.60 mm**, SMA → PS1 4.25 → **48.80 mm**, coax → nearest live region 15.85 mm, ±3/±6 mm movement envelope ≥ 20.9 mm to live | Trial done; first-article assembly sequence OPEN |
| C2 | Enclosure assembly + worst case | Rebuilt, no solid interference. ±0.2 mm X/Y/Z shifts with body and print tolerances. Corrections: J1 wall relief pocket (worst case 0.00 → 0.33 mm), RJ45 opening 0.9 mm (0.13 → 0.42 mm). USB-C overmold 0.35/0.37 mm realistic worst case | Model done; physical fit OPEN |
| C3 | Insulation assessment | All conductive parts, insulation systems, accessible metal, cable movement. All SELV metal ≥ 10.27 mm from MAINS pins. Findings F1–F6 OPEN (F1: LAN adapter / J1 IDC socket 0.82–1.32 mm above relay contact halves) | **Not independent**; independent review OPEN |
| C4 | Antenna | GW.15.2113 **HOLD**; Taoglas inquiry drafted, **not sent**. GW.11.A113 (2.3 dBi) preferred alternative. Espressif cert antenna TFPD05H08750011 (IPEX, no SMA) evaluated. Monopole vs dipole conflict between Espressif documents OPEN | OPEN |
| C5 | NBTC / safety / EMC / RF / TISI | Preparation list; TISI classification to confirm with TISI | Desk only |
| C6 | RD-136 | Scope 249 segments / 21 nets; no MAINS or safety nets; 0 acute junctions after R7C; staircase removed; SPI, USB and under-module consequences bounded | **CLOSED with evidence**; reviewer sign-off requested |
| C7 | THT solid pads | J5 shield kept solid (ESD return path) with process and inspection criteria. J6.6: thermal reliefs on In1/In4, solid on F/B via zone-connection-only DRU rules; no starved thermal | Done |
| C8 | Native checks + package | See below | Done (desk) |

## C8: native checks on board 508c0e4a
- **Native KiCad 10.0.4 DRC** (SWIG backend, after native zone refill):
  - **0 errors**, 0 unconnected;
  - 129 warnings, all `lib_footprint_mismatch`, identical to R7 final (`R7C_drcwarn_vs_R7final.txt`).
  - No clearance, width or creepage rule was changed. The only DRU change is two zone-connection rules for J6.6.
  - kicad-cli `--schematic-parity` is not reachable from the analysis VM; parity was checked with the netlist script instead.
- **Netlist parity vs the R7 schematic:** PASS (199 components, 0 differences; H1–H3 are board-only holes).
- **iso_check:** PASS-SCREEN, ≥ 8.500 mm on all 6 layers; MAINS → NPTH 9.007 mm.
- **lockdiff vs a3885905:**
  - placements identical (202);
  - zone outlines identical (11);
  - MAINS nets unchanged;
  - the only track change is LAN_3V3, a redundant overlap segment whose copper is geometrically identical.
- **Mechanical:** `hardware/enclosure/svc100_din_evt/r7c/` holds the assembly STEP, base/cover/foot/button/LAN bracket/blank STEP, logs and JSON.

## Status (unchanged)
- PCB fabrication: **NO-GO**
- 230 VAC / physical energisation: **NO-GO**
- External design-file upload: **NO-GO**
- Production / production tag: **NO**
- Physical EVT tests: **NOT done**
- Safety, EMC and RF certification: **NOT claimed**
