# RD-175 — RV1 TMOV: lead diameter against the 0.8 mm hole

**Result:** the baseline footprint does not fit the part. I made a correction **candidate**. It is kept outside the baseline and waits for MAINS engineering approval.

## 1. Part and data

| Item | Value | Source |
|---|---|---|
| BOM MPN | **Littelfuse TMOV14RP300E** (RV1): 14 mm thermally protected MOV, 300 VAC, nets AC_LF / AC_N | R7E BOM export, netlist |
| Datasheet | Littelfuse "TMOV and iTMOV Varistor Series", **revision June 10, 2010**, page 7 "Device Dimensions" | read in the browser (Mouser-hosted copy) |
| Lead diameter (Dia b), 14 mm, 115–420 V | **0.76 – 0.86 mm** | datasheet |
| Lead spacing e | 6.5 – 8.5 mm | datasheet |
| Disc Dia D | 13.5 – 17.0 mm | datasheet |
| Thickness E (300–460 V) | ≤ 11.0 mm | datasheet |
| Seated height A | 17.0 – 22.0 mm | datasheet |
| Soldering | wave solderable (datasheet description) | datasheet |

The 2010 revision was the one reachable. If Littelfuse has a newer revision, it must be checked before the decision.

## 2. Check of the baseline footprint `RV_Disc_D15.5mm_W11mm_P7.5mm` (KiCad stock)

| Check | Value | Result |
|---|---|---|
| Finished hole | 0.80 mm | **FAIL**: lead max 0.86 > 0.80. A lead at nominal 0.81 leaves −0.01…+0.04 mm, so it cannot be inserted reliably and gives no solder fill |
| Recommended hole (lead max + 0.2…0.25 mm, IPC-2222 class B practice) | 1.06 – 1.11 mm | → **1.1 mm** |
| Pad | Ø1.8 mm | ring 0.50 at 0.8 → **0.35 at 1.1** (≥ 0.25 min ring for a MAINS THT part is a reasonable internal rule) |
| Pitch | 7.5 mm diagonal (pad 2 at +7.5 / +6.7) | within e 6.5–8.5 (leads formed by the maker) |
| Body outline in the footprint | Ø15.5 | **note:** Dia D can be 17.0. The RD-167 CAD already uses 17.0 × 11.0 × 22.0, so the enclosure check is valid. The board courtyard is smaller than the part maximum, but no SMD parts are under it (to keep that way) |
| Solderability | 1.8 / 1.1 pad-to-hole with 1.6 mm board, wave or selective solder | expected good; confirm in the EVT solder inspection |

## 3. Candidate (NOT in the baseline)

Folder: `hardware/kicad/candidates/R7F_RD175_RV1_drill1p1/` (complete project copy).
- RV1 → footprint `svc_din:RV_Disc_D15.5mm_W11mm_P7.5mm_Drill1.1_TMOV14` (stock footprint with drill 1.1).
- Pad size, pad positions, footprint position and all tracks and zones are unchanged.

**Copper diff, candidate vs baseline (`main` after RD-173):**

| Item | Result |
|---|---|
| Pad outlines (all 549 pads) | identical. Clearance and creepage to every other net are unchanged |
| MAINS copper outside the holes, per layer | 0.000 mm² symmetric difference on all 6 layers |
| Copper removed | only inside the 2 RV1 barrels: 0.448 mm² per pad per layer (hole Ø0.8 → Ø1.1) |
| Native DRC (KiCad 10.0.4, project rules) | **0 errors**; the same 6 warnings as the baseline; no warning on RV1 |

**Request:** approval of this MAINS change by the MAINS reviewer and the independent assessor before it is imported into the baseline. Until then the baseline keeps drill 0.8, which is **not fabricable with this part**. Fabrication was already NO-GO.
