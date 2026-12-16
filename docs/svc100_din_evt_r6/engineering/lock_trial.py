#!/usr/bin/env python3
"""Protect every pre-existing copper object on a disposable routing input."""
import sys
import pcbnew
assert '/tmp/' in sys.argv[1]
b = pcbnew.LoadBoard(sys.argv[1])
for item in b.GetTracks():
    item.SetLocked(True)
for fp in b.GetFootprints():
    fp.SetLocked(True)
pcbnew.SaveBoard(sys.argv[1], b)
print('Locked', len(b.GetTracks()), 'copper objects and all footprints')
