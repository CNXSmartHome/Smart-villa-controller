#!/usr/bin/env python3
"""verify.py BASE NEW : MAINS/KEEP copper identity, footprint placement identity, pad-net identity, zone-definition identity."""
import re, sys, hashlib
KEEP = {'AC_L','AC_LF','AC_N','COM','COM_F','OUT1','OUT2','OUT3','OUT4','SW','BST'}
MAINS = KEEP - {'SW', 'BST'}
def bal(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: return j + 1
def tops(t, head):
    out = []; pat = re.compile(r'\n\t\(%s[ \n]' % head); i = 0
    while True:
        m = pat.search(t, i)
        if not m: return out
        a = m.start() + 2; e = bal(t, a); out.append(t[a:e]); i = e
def norm(b): return re.sub(r'\s*\(uuid "[^"]*"\)', '', re.sub(r'\s*\(locked yes\)', '', b)).strip()
def copper(t, nets):
    S = []
    for h in ('segment', 'arc', 'via'):
        for b in tops(t, h):
            n = re.search(r'\(net "([^"]*)"\)', b)
            if n and n.group(1) in nets: S.append(norm(b))
    return sorted(S)
def fps(t):
    out = {}
    for b in tops(t, 'footprint'):
        ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1)
        at = re.search(r'\n\t\t\(at ([^)]*)\)', b).group(1); lay = re.search(r'\n\t\t\(layer "([^"]+)"\)', b).group(1)
        pads = tuple(sorted(re.findall(r'\(pad "([^"]*)".*?\(net "([^"]*)"\)', b, re.S)))
        out[ref] = (at, lay, pads)
    return out
def zones(t):
    return sorted(hashlib.md5(re.sub(r'\(filled_polygon.*', '', norm(b), flags=re.S).encode()).hexdigest() for b in tops(t, 'zone'))
A, B = open(sys.argv[1]).read(), open(sys.argv[2]).read()
mA, mB = copper(A, MAINS), copper(B, MAINS)
kA, kB = copper(A, KEEP - MAINS), copper(B, KEEP - MAINS)
fA, fB = fps(A), fps(B)
moved = [r for r in fA if r in fB and fA[r][:2] != fB[r][:2]]
padnet = [r for r in fA if r in fB and fA[r][2] != fB[r][2]]
print('MAINS copper objects base %d new %d -> %s' % (len(mA), len(mB), 'IDENTICAL' if mA == mB else 'DIFFERENT'))
print('buck SW/BST copper base %d new %d -> %s' % (len(kA), len(kB), 'IDENTICAL' if kA == kB else 'DIFFERENT'))
print('footprints base %d new %d; moved %d %s' % (len(fA), len(fB), len(moved), moved[:20]))
print('pad net assignment changes: %d %s' % (len(padnet), padnet[:10]))
zA, zB = zones(A), zones(B)
print('zone definitions (fills ignored):', 'IDENTICAL' if zA == zB else 'DIFFERENT')
