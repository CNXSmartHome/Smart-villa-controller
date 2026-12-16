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
for name, dx, dy in [('joint-west', -0.15, 0)]:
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
    # Bounded RD-93 experiment: replace only two explicitly identified +5V
    # segments, retaining the original 0.8 mm width and both outside endpoints.
    ids = {'02e0ce32-eb75-49ef-8aba-3330770394a9',
           '2ffed861-dd47-49c0-ab46-97136b61122a'}
    removed = [t for t in board.GetTracks() if t.m_Uuid.AsString() in ids]
    assert len(removed) == 2 and all(t.GetNetname() == '+5V' for t in removed)
    netcode = removed[0].GetNetCode()
    for item in removed:
        board.Remove(item)
    points = [(121.2,109.8),(120.6,110.4),(120.6,111.0),(121.7,112.1)]
    for a, b in zip(points, points[1:]):
        track = pcbnew.PCB_TRACK(board)
        track.SetStart(pcbnew.VECTOR2I(*[pcbnew.FromMM(v) for v in a]))
        track.SetEnd(pcbnew.VECTOR2I(*[pcbnew.FromMM(v) for v in b]))
        track.SetLayer(pcbnew.F_Cu)
        track.SetWidth(pcbnew.FromMM(0.8))
        track.SetNetCode(netcode)
        board.Add(track)
    dest = target / (name + '.kicad_pcb')
    pcbnew.SaveBoard(str(dest), board)
    for ext in ['.kicad_pro', '.kicad_dru']:
        shutil.copyfile(source.with_suffix(ext), dest.with_suffix(ext))
    shutil.copyfile(source.parent / 'fp-lib-table', target / 'fp-lib-table')
    shutil.copytree(source.parent / 'svc_din.pretty', target / 'svc_din.pretty', dirs_exist_ok=True)
    print(dest)
