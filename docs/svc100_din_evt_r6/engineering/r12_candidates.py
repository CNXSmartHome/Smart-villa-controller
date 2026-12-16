#!/usr/bin/env python3
"""RD-92 disposable candidates only; never writes the canonical board.
R12-only translations within x121..126/y109..113. Preserve PSU_SENSE
by a 0.25 mm stub to its former pad centre. All other copper protected.
Native DRC must reject geometrically invalid candidates.
"""
from pathlib import Path
import shutil
import sys
import pcbnew
source = Path(sys.argv[1]).resolve()
target = Path(sys.argv[2]).resolve()
assert target != source.parent
target.mkdir(parents=True, exist_ok=True)
for name, dx, dy in [('west', -0.6, 0), ('south', 0, 0.7), ('north', 0, -0.7)]:
    board = pcbnew.LoadBoard(str(source))
    fp = board.FindFootprintByReference('R12')
    pad = next(p for p in fp.Pads() if p.GetNumber() == '2')
    old = pcbnew.VECTOR2I(pad.GetPosition())
    fp.Move(pcbnew.VECTOR2I(pcbnew.FromMM(dx), pcbnew.FromMM(dy)))
    stub = pcbnew.PCB_TRACK(board)
    stub.SetStart(old)
    stub.SetEnd(pad.GetPosition())
    stub.SetWidth(pcbnew.FromMM(0.25))
    stub.SetLayer(pcbnew.F_Cu)
    stub.SetNetCode(pad.GetNetCode())
    board.Add(stub)
    dest = target / (name + '.kicad_pcb')
    pcbnew.SaveBoard(str(dest), board)
    for ext in ['.kicad_pro', '.kicad_dru']:
        shutil.copyfile(source.with_suffix(ext), dest.with_suffix(ext))
    print(dest)
