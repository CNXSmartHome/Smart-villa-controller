"""accept.py OLD NEW -> prints opens/violations of both and ACCEPT/REJECT (fewer opens, no new clearance violations)."""
import sys, subprocess, re, os
H = os.path.dirname(os.path.abspath(__file__))
def stat(p):
    o = subprocess.run([sys.executable, H + '/opens.py', p], capture_output=True, text=True).stdout
    c = subprocess.run([sys.executable, H + '/clr.py', p], capture_output=True, text=True).stdout
    n = int(re.search(r'OPEN (\d+)', o).group(1)); v = sum(int(x) for x in re.findall(r"\): (\d+)", c.splitlines()[0]))
    return n, v, o
a, b = stat(sys.argv[1]), stat(sys.argv[2])
print('old open %d viol %d | new open %d viol %d -> %s' % (a[0], a[1], b[0], b[1], 'ACCEPT' if (b[0] < a[0] and b[1] <= a[1]) else 'REJECT'))
