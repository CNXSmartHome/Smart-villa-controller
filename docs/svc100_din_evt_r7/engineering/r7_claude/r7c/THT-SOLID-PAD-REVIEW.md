# EVT-R7C C7: review of THT pads with solid zone connection

**Instruction followed:** review each pad. Do **not** convert all of them to thermal relief. Evidence: `R7C_tht_solid_pads.txt` / `.json`.

## Inventory (board `a3885905…`, before R7C)
Solid connections exist only where a pad-level `zone_connect 2` was set in RD-140, to fix "starved thermal" DRC errors. The zones themselves default to thermal reliefs (gap 0.4, spoke 0.4).

| Pad | Type | Net | Solid on (plane area) | Why solid |
|---|---|---|---|---|
| J5 SH ×4 (USB4105 shell stakes) | THT, drill 0.6, pad 1.0 × 1.8/2.1 | GND | F.Cu 2464, B.Cu 1750, In1 4311, In4 4311 mm² | RD-140 starved-thermal fix; also the ESD/shield return path for RD-154 |
| J6.6 (JST PH 2.0 mm, HMI cable GND) | THT, drill 0.75, pad 1.2 × 1.75 | GND | F.Cu 12, B.Cu 6, **In1 4315, In4 4315** mm² | RD-140 fix. The spokes on F/B landed on small isolated GND islands. |
| U2.39 thermal vias (×13) + GND pad | via-in-pad 0.2 / SMD | GND | F.Cu 109 mm² | Module thermal/GND pad (reflow). Not THT, so out of scope. |
| R56.2 | SMD 0603 | GND | B.Cu 11 mm² | Recorded deviation (RD-152). Not THT. |

## Per-pad assessment

**J5 shell stakes: keep SOLID (no change)**
- *Function:* the low-inductance path from the USB shell to the GND planes. That path is the ESD discharge route in the IEC 61000-4-2 plan; spokes would add inductance where the ESD current enters.
- *Process:* USB4105 is a reflow part, with the shell stakes soldered as **pin-in-paste**. Heat flows into four planes (≈ 12.8 cm² of copper connected). Risks are incomplete barrel fill and cold top fillets.
- *Manufacturing controls:*
  - paste overprint / step-up stencil aperture on the stakes, sized by the assembler;
  - reflow profile with an adequate soak, verified with a thermocouple on a J5 stake of the first-article board;
  - no hand rework without board preheat.
- *Inspection criteria:*
  - IPC-A-610 class 2 through-hole solder:
    - ≥ 75 % vertical fill as the target;
    - IPC-A-610 allows reduced fill (50 %) for class 2 on leads connected to thermal/heat-sink planes; confirm the clause in the IPC-A-610 edition the assembler uses.
  - 100 % visual of the solder-side fillets.
  - X-ray of all four stakes on the first article.
  - Shell pull/rock test on the first article. The USB shell is a mechanical load path.

**J6.6 (HMI header GND): CHANGED, targeted**
- *Finding:* solid on In1 and In4 connects the pin to ≈ 8.6 cm² of plane copper. J6 is hand- or selective-soldered, so this is the pad most likely to give a cold joint. Its electrical role (HMI logic ground, low current) does not need a solid inner-plane connection.
- *Correction (R7C):*
  1. The pad-level solid override was removed.
  2. Two zone-connection-only custom rules were added to `svc100_din_main_evt.kicad_dru`:
     - **thermal reliefs on inner layers (In1/In4)**;
     - **solid on outer layers (F.Cu/B.Cu)**. The outer layers are where the small GND islands starved the spokes in RD-119..140.
  3. No clearance, width or creepage value was changed.
- *Result after native refill* (`R7C_drc_violations_swig.json`, `R7C_J6_6_connection.txt`):
  - native DRC **0 errors**, including **no starved thermal**;
  - In1/In4: perimeter copper contact 100 % → **21 %** (spokes);
  - F.Cu/B.Cu unchanged (solid);
  - J5 unchanged.
- *Process:* selective solder or hand solder with preheat. Inspection: IPC-A-610 class 2 fill and fillets, visual.

**Not changed:** all other THT pads already use thermal reliefs (zone default). MAINS pads were not touched (iso_check unchanged at 8.500 mm).
