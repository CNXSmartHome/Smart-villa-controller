"""pair.py : build a coupled differential pair (two polylines) from a centerline by parallel offset (mitre joins,
45-degree corners in the centerline give 45-degree corners in both tracks). Returns (left, right) point lists, where
left is to the left of the direction of travel."""
from shapely.geometry import LineString
def pair(center, pitch):
    L = LineString(center)
    a = L.offset_curve(pitch / 2, join_style=2, mitre_limit=5)
    b = L.offset_curve(-pitch / 2, join_style=2, mitre_limit=5)
    return [tuple(round(v, 4) for v in p) for p in a.coords], [tuple(round(v, 4) for v in p) for p in b.coords]
def length(pts):
    return sum(((p[0]-q[0])**2+(p[1]-q[1])**2)**.5 for p, q in zip(pts, pts[1:]))
