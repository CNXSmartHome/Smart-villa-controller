"""A8 preliminary PCB blanks (outline + mounting holes only). Placement is done after KiCad 10 'Update PCB from Schematic' on the Mac.
Geometry per R8_PO_DECISION_SOURCING_A8.md: PCB width 100.0 mm (DIN 43880 6M = 105 mm outer, own 3D-print enclosure)."""
import pcbnew, sys
O = (100.0, 100.0)            # board origin on the KiCad page (mm)
A = dict(w=100.0, d=81.5); B = dict(w=100.0, d=35.7); B_Y0 = 23.0   # PCB B band starts 23.0 mm from Edge 1 on PCB A
STAND = [(3.5, 3.5), (96.5, 3.5), (3.5, 32.2), (96.5, 32.2)]          # in PCB B coords; shared stack screw: insert <- PCB A <- 11 mm standoff <- PCB B <- M3 screw
EXTRA_A = [(95.0, 5.0), (95.0, 76.5)]                                  # extra PCB A supports in terminal spare corners
def mm(v): return pcbnew.FromMM(v)
def board(w, d, holes, path, title):
    b = pcbnew.BOARD(); b.SetCopperLayerCount(4)
    r = pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(mm(0.1))
    r.SetStart(pcbnew.VECTOR2I(mm(O[0]), mm(O[1]))); r.SetEnd(pcbnew.VECTOR2I(mm(O[0]+w), mm(O[1]+d))); b.Add(r)
    for x, y in holes:   # 3.2 mm NPTH as Edge.Cuts circles (M3 clearance); keepout for heads/standoffs drawn on Cmts.User
        c = pcbnew.PCB_SHAPE(b); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetLayer(pcbnew.Edge_Cuts); c.SetWidth(mm(0.1))
        c.SetCenter(pcbnew.VECTOR2I(mm(O[0]+x), mm(O[1]+y))); c.SetEnd(pcbnew.VECTOR2I(mm(O[0]+x+1.6), mm(O[1]+y))); b.Add(c)
        k = pcbnew.PCB_SHAPE(b); k.SetShape(pcbnew.SHAPE_T_CIRCLE); k.SetLayer(pcbnew.Cmts_User); k.SetWidth(mm(0.1))
        k.SetCenter(pcbnew.VECTOR2I(mm(O[0]+x), mm(O[1]+y))); k.SetEnd(pcbnew.VECTOR2I(mm(O[0]+x+3.5), mm(O[1]+y))); b.Add(k)
    t = pcbnew.PCB_TEXT(b); t.SetText(title); t.SetLayer(pcbnew.Cmts_User); t.SetPosition(pcbnew.VECTOR2I(mm(O[0]), mm(O[1]-4))); b.Add(t)
    tb = b.GetTitleBlock(); tb.SetTitle(title); tb.SetRevision('R8-A8 preliminary placement - NOT for fabrication'); tb.SetCompany('CNX Smart Solutions Co., Ltd.')
    b.Save(path)
holesA = [(x, B_Y0 + y) for x, y in STAND] + EXTRA_A
board(A['w'], A['d'], holesA, 'svc_pwr.kicad_pcb', 'SVC R8-A8 PCB A Power/Output/Safety 100.0 x 81.5 mm')
board(B['w'], B['d'], STAND, 'svc_cpu.kicad_pcb', 'SVC R8-A8 PCB B CPU/Comm 100.0 x 35.7 mm')
print('ok')
