from proto633 import *
from OCP.TopAbs import TopAbs_EDGE,TopAbs_FORWARD,TopAbs_REVERSED
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Vec2d,gp_Ax2d,gp_Pnt2d,gp_Dir2d
from OCP.Interface import Interface_Static
def edges(s):return visit(s,TopAbs_EDGE,TopoDS.Edge)
def wires(s):return visit(s,TopAbs_WIRE,TopoDS.Wire)
def cone(f):return BRepAdaptor_Surface(f).GetType()==GeomAbs_Cone
def coords(f):
    a=BRepAdaptor_Surface(f)
    return [a.Value(u,v).Coord() for u,v in [(0,0),(.1,0),(0,1)]]
def select(n,sh):
    a=[f for f in faces(sh) if cone(f)]
    return sorted(a,key=radial)[n%2*-1]
def parents(master):
    side={}
    for f in faces(master):
        if not cone(f):continue
        lo,hi=box(f)
        for n in range(30):
            if abs(lo-X[n])<.001 and abs(hi-X[n+1])<.001 and abs(radial(f)-((t if n%2 else h)[n]+(t if n%2 else h)[n+1])/2)<4:
                side[n]=f
    return side
if __name__=='__main__':
    ma=br('master');side=parents(ma);print(len(side),sorted(side))
    for n in [0,1]:
        f=side[n];rootf=select(n,br('proto'+data[n]['row']))
        for ff in (f,rootf):print(ff.Orientation(),coords(ff))
        e=next(edges(rootf));print(BRep_Tool.CurveOnSurface_s(e,rootf,0.,0.).Value(0).Coord())
