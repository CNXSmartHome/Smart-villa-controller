"""Minimal KiCad 10 .kicad_pcb footprint/pad reader + footprint mover (text level, keeps everything else byte-identical)."""
import re, math
def blocks(t):
    out = []; i = 0
    while True:
        i = t.find('\n\t(footprint "', i)
        if i < 0: return out
        s = i + 2; d = 0; j = s
        while True:
            c = t[j]
            if c == '(': d += 1
            elif c == ')':
                d -= 1
                if d == 0: break
            elif c == '"':
                j += 1
                while t[j] != '"': j += 2 if t[j] == '\\' else 1
            j += 1
        out.append((s, j + 1)); i = j
def footprints(t):
    fps = {}
    for s, e in blocks(t):
        b = t[s:e]
        ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1)
        m = re.search(r'\n\t\t\(at (-?[\d.]+) (-?[\d.]+)(?: (-?[\d.]+))?\)', b)
        x, y, r = float(m.group(1)), float(m.group(2)), float(m.group(3) or 0)
        layer = re.search(r'\n\t\t\(layer "([^"]+)"\)', b).group(1)
        pads = []
        for pm in re.finditer(r'\n\t\t\(pad "([^"]*)" \w+ \w+\s*\n?\s*\(at (-?[\d.]+) (-?[\d.]+)(?: (-?[\d.]+))?\)(.*?)\n\t\t\)', b, re.S):
            num, dx, dy = pm.group(1), float(pm.group(2)), float(pm.group(3))
            nm = re.search(r'\(net (?:\d+ )?"([^"]*)"\)', pm.group(5))
            a = math.radians(-r)
            px = x + dx * math.cos(a) - dy * math.sin(a); py = y + dx * math.sin(a) + dy * math.cos(a)
            pads.append((num, px, py, nm.group(1) if nm else None))
        fps[ref] = dict(x=x, y=y, rot=r, layer=layer, pads=pads, span=(s, e), lib=re.match(r'\(footprint "([^"]+)"', b).group(1))
    return fps
def move(t, ref, x, y, rot=None):
    for s, e in blocks(t):
        b = t[s:e]
        if re.search(r'\(property "Reference" "%s"' % re.escape(ref), b):
            m = re.search(r'\n\t\t\(at (-?[\d.]+) (-?[\d.]+)(?: (-?[\d.]+))?\)', b)
            r = rot if rot is not None else float(m.group(3) or 0)
            nb = b[:m.start()] + f'\n\t\t(at {x:.3f} {y:.3f}' + (f' {r:g}' if r else '') + ')' + b[m.end():]
            # property/pad (at) entries carry the absolute footprint rotation in KiCad files; keep them unchanged when rot is unchanged
            return t[:s] + nb + t[e:]
    raise KeyError(ref)
def courtyard(t, f):
    """Absolute courtyard bbox (xmin, ymin, xmax, ymax) from F.CrtYd/B.CrtYd graphics; fallback pads +0.5 mm."""
    b = t[f['span'][0]:f['span'][1]]; xs, ys = [], []
    for ch in b.split('\n\t\t(')[1:]:
        if not ch.startswith('fp_') or 'CrtYd' not in ch: continue
        for m in re.finditer(r'\((?:start|end|center|mid|xy) (-?[\d.]+) (-?[\d.]+)\)', ch):
            xs.append(float(m.group(1))); ys.append(float(m.group(2)))
        if ch.startswith('fp_circle'):
            c = re.search(r'\(center (-?[\d.]+) (-?[\d.]+)\)\s*\(end (-?[\d.]+) (-?[\d.]+)\)', ch)
            if c:
                cx, cy, ex, ey = map(float, c.groups()); rr = math.hypot(ex - cx, ey - cy)
                xs += [cx - rr, cx + rr]; ys += [cy - rr, cy + rr]
    if not xs:
        px = [p[1] for p in f['pads']]; py = [p[2] for p in f['pads']]
        return (min(px) - 1, min(py) - 1, max(px) + 1, max(py) + 1)
    a = math.radians(-f['rot']); pts = []
    for x in (min(xs), max(xs)):
        for y in (min(ys), max(ys)):
            pts.append((f['x'] + x * math.cos(a) - y * math.sin(a), f['y'] + x * math.sin(a) + y * math.cos(a)))
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
