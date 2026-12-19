from core633 import *
from OCP.TopAbs import TopAbs_FACE,TopAbs_WIRE,TopAbs_SHELL,TopAbs_VERTEX
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRep import BRep_Tool
from OCP.GeomAbs import GeomAbs_Cone
def visit(s,k,cast):
    ex=TopExp_Explorer(s,k)
    while ex.More():
        yield cast(ex.Current());ex.Next()
def faces(s):return visit(s,TopAbs_FACE,TopoDS.Face)
def box(s):
    b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b,False,False);return b.CornerMin().X(),b.CornerMax().X()
def radial(f):
    pts=[BRep_Tool.Pnt_s(p) for p in visit(f,TopAbs_VERTEX,TopoDS.Vertex)]
    return sum(math.hypot(p.Y(),p.Z()) for p in pts)/len(pts)
def proto(n):
    r=data[n];a,b=X[n:n+2];u,v=h[n:n+2];p,q=t[n:n+2]
    gap=min(1.5,.008*min(p-u,q-v))
    raw=loft(r,centers[n],(p-u)*.57+4)
    if n%2:u+=gap;v+=gap
    else:p-=gap;q-=gap
    sh=one(BRepAlgoAPI_Common(raw,ring(a,b,u,v,p,q,pi)).Shape())
    assert len(list(faces(sh)))==5
    assert abs(volume(sh)/volume(br(r['row']))-1)<.00001
    BRepTools.Write_s(sh,'work/proto'+r['row']+'.brep')
    print(r['row'],flush=True)
if __name__=='__main__':
    for n in range(30):proto(n)
