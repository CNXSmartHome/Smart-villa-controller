import sys, xml.etree.ElementTree as ET
def nets(p):
    r=ET.parse(p).getroot(); out={}
    for n in r.iter('net'):
        out[n.get('name').lstrip('/')]=frozenset((x.get('ref'),x.get('pin')) for x in n.iter('node'))
    return out
a=nets(sys.argv[1]); b=nets(sys.argv[2]); ren={'USB_DP':'USB_P','USB_DM':'USB_N'}
print('nets',len(a),len(b))
print('identical pin groupings:', set(a.values())==set(b.values()))
for k,v in ren.items(): print(k,'->',v,'same pins:',a.get(k)==b.get(v),sorted(a.get(k,[])))
print('all other nets unchanged:', all(b.get(n)==a[n] for n in a if n not in ren))
