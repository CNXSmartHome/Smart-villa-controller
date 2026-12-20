import sys; sys.path.insert(0,'../pipe')
from ed import Ed, check
from shapely.geometry import LineString
import json
cfg=json.load(open(sys.argv[1])); E=Ed(cfg['base'])
E.delete(segs=lambda d:d['net'] in cfg['nets'], vias=lambda d:d['net'] in cfg['nets'])
for net,lay,pts in cfg['segs']: E.seg(net,lay,0.2,[tuple(p) for p in pts])
for net,x,y in cfg['vias']: E.via(net,x,y)
E.save(cfg['out'])
r=check(cfg['out'],nets=set(cfg['nets']))
for x in r: print(x)
print('violations',len(r))
