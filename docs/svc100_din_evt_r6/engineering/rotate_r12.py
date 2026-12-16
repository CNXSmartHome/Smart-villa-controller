#!/usr/bin/env python3
"""Disposable 180-degree R12 experiment; preserve original copper except
one identified PSU_SENSE escape segment in x124..125.9/y110.9..112.8.
"""
import sys
from pathlib import Path
import shutil
import pcbnew
src=Path(sys.argv[1]).resolve(); dest=Path(sys.argv[2]).resolve()
assert '/tmp/' in str(dest)
dest.parent.mkdir(parents=True,exist_ok=True)
b=pcbnew.LoadBoard(str(src))
fp=b.FindFootprintByReference('R12'); fp.SetOrientationDegrees(180)
tracks=[t for t in b.GetTracks() if t.m_Uuid.AsString()=='492a6062-dded-45e0-9002-51fe4fd45faf']
assert len(tracks)==1 and tracks[0].GetNetname()=='PSU_SENSE'
b.Remove(tracks[0])
for t in list(b.GetTracks()):
    if t.GetNetname()=='PSU_SENSE' and t.GetLength()<pcbnew.FromMM(.3) and pcbnew.ToMM(t.GetStart().x)>122 and pcbnew.ToMM(t.GetStart().x)<125:
        b.Remove(t)
pcbnew.SaveBoard(str(dest),b)
for ext in ['.kicad_pro','.kicad_dru']:
    shutil.copyfile(src.with_suffix(ext),dest.with_suffix(ext))
shutil.copyfile(src.parent/'fp-lib-table',dest.parent/'fp-lib-table')
shutil.copytree(src.parent/'svc_din.pretty',dest.parent/'svc_din.pretty',dirs_exist_ok=True)
print(dest)
