# SVC-100 DIN EVT - BOM and assembly alternatives (RD-21, RD-26)

| File | Content |
|---|---|
| `hardware/kicad/svc100_din_main_evt/svc100_din_main_evt_bom.csv` | main PCB BOM (190 BOM parts, sheets 01-05) |
| `hardware/kicad/svc100_din_main_evt/bom/*_{LAN,LAN-RTC,WIFI,WIFI-RTC}.csv` | main PCB assembly variants |
| `hardware/kicad/svc100_din_hmi_evt/svc100_din_hmi_evt_bom.csv` | HMI PCB BOM (15 parts) |
| `docs/svc100_din_evt_layout/BOM-ALTERNATES.csv` | copy of the R1.3c alternates table (U16, clamps, input options) |

## Input pull-up / filter options (RD-21) - unchanged
| Option | Pull-up | Filter C | Role |
|---|---|---|---|
| A | 47k | 100 nF | **EVT baseline** (fitted on the default build) |
| B | 68k | 68 nF | EVT assembly alternative |
| C | 100k | 47 nF | EVT assembly alternative |
Same footprints (0603) for all three, so the layout supports A/B/C with no change. The production option is **not** selected; RD25-INPUT-STAGE.md lists what EVT must measure first.
