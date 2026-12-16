#!/usr/bin/env python3
"""Compare MAINS geometry using KiCad's parser, independent of text formatting.
Run with KiCad's bundled Python; dimensions are integer nanometres.
"""
import collections
import json
import sys
import pcbnew

MAINS = {'AC_L', 'AC_LF', 'AC_N', 'COM', 'COM_F', 'OUT1', 'OUT2', 'OUT3', 'OUT4'}

def copper(path):
    board = pcbnew.LoadBoard(path)
    result = []
    for item in board.GetTracks():
        if item.GetNetname() not in MAINS:
            continue
        endpoints = tuple(sorted(((item.GetStart().x, item.GetStart().y),
                                  (item.GetEnd().x, item.GetEnd().y))))
        result.append((item.GetClass(), item.GetNetname(), endpoints,
                       item.GetWidth(item.TopLayer()) if isinstance(item, pcbnew.PCB_VIA) else item.GetWidth(), tuple(item.GetLayerSet().Seq()),
                       item.GetDrillValue() if isinstance(item, pcbnew.PCB_VIA) else None))
    return collections.Counter(result), board.GetCopperLayerCount()

a, layers_a = copper(sys.argv[1])
b, layers_b = copper(sys.argv[2])
same = a == b and sum(a.values()) == 103
print(json.dumps({'reference_objects': sum(a.values()), 'candidate_objects': sum(b.values()),
                  'removed': sum((a-b).values()), 'added': sum((b-a).values()),
                  'reference_layers': layers_a, 'candidate_layers': layers_b,
                  'result': 'PASS' if same else 'FAIL'}, indent=2))
sys.exit(0 if same else 1)
