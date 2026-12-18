#!/usr/bin/env python3
"""build.py BASE.kicad_pcb FAN_SNIPPET.txt ROUTED.ses OUT.kicad_pcb  (ses may be '-')"""
import sys, subprocess, re
base, fan, ses, out = sys.argv[1:5]
if ses != '-':
    subprocess.run([sys.executable, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'ses2kicad.py'), base, ses, out + '.tmp'], check=True)
else:
    # rip only
    subprocess.run([sys.executable, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'ses2kicad.py'), base, '/dev/null', out + '.tmp'], check=False)
t = open(out + '.tmp').read()
snip = open(fan).read() if fan != '-' else ''
idx = t.find('\n\t(zone') + 1
t = t[:idx] + snip + t[idx:]
open(out, 'w').write(t)
