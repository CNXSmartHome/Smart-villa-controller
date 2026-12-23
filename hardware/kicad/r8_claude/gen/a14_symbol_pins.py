"""RD-A14-01: extract (pin number -> pin name) of every symbol embedded in the given schematics' lib_symbols,
plus which footprints/values use it. Output used by a14_symbol_audit.py to compare against manufacturer pin tables."""
import re, sys, json
def lib_block(t):
    i = t.find('(lib_symbols'); d = 0; j = i
    while True:
        c = t[j]
        if c == '(': d += 1
        elif c == ')':
            d -= 1
            if d == 0: return t[i:j]
        j += 1
def symbols(path):
    t = open(path).read(); blk = lib_block(t)
    heads = [m for m in re.finditer(r'\(symbol "([^"]+:[^"]+)"', blk)]
    out = {}
    for k, m in enumerate(heads):
        body = blk[m.start(): heads[k + 1].start() if k + 1 < len(heads) else len(blk)]
        pins = re.findall(r'\(pin (\w+) \w+ \(at [^)]*\) \(length [^)]*\)(?: \(hide yes\))? \(name "([^"]*)".*?\(number "([^"]*)"', body)
        out[m.group(1)] = sorted({(n, nm, et) for et, nm, n in pins}, key=lambda x: (len(x[0]), x[0]))
    # which instances use it
    use = {}
    for m in re.finditer(r'\(symbol \(lib_id "([^"]+)"\).*?\(property "Reference" "([^"]+)".*?\(property "Value" "([^"]*)".*?\(property "Footprint" "([^"]*)"', t):
        use.setdefault(m.group(1), []).append((m.group(2), m.group(3)[:60], m.group(4)))
    return out, use
if __name__ == '__main__':
    res = {}
    for f in sys.argv[1:]:
        s, u = symbols(f)
        for k, v in s.items():
            e = res.setdefault(k, {'pins': v, 'files': [], 'uses': []})
            if e['pins'] != v: e.setdefault('conflict', []).append(f)
            e['files'].append(f.split('/')[-1]); e['uses'] += [x for x in u.get(k, [])]
    json.dump(res, sys.stdout, indent=1)
