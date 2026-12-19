from core633 import *
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
with (out/'Attachments.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow('row blade_count root free_end tip_clearance_radial_mm neighbor_distance_mm'.split())
    for i,r in enumerate(data):
        N=int(r['count']);a=br(r['row'])
        d=BRepExtrema_DistShapeShape(a,move(a,2*pi/N),.01)
        assert d.IsDone()
        dist=d.Value();print(r['row'],dist,flush=True)
        assert dist>.01
        w.writerow([r['row'],N,'casing' if i%2 else 'shaft_drum','hub' if i%2 else 'casing',min(1.5,.008*min(t[i]-h[i],t[i+1]-h[i+1])),dist]);f.flush()
