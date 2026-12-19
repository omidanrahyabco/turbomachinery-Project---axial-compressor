"""Python 3.12 + cadquery-ocp-novtk 8.0.1.1.0, millimetres. Run in folder with blade_rows.csv."""
import sys,math,csv,time
from pathlib import Path
from math import sin,cos,pi,sqrt,tan,atan,radians,degrees
root=Path(__file__).resolve().parent
sys.path.insert(0,str(Path('work/cad').resolve()))
from OCP.gp import gp_Pnt,gp_Ax1,gp_Dir,gp_Trsf
from OCP.collections import HArray1_gp_Pnt
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge as Edge,BRepBuilderAPI_MakeWire as Wire,BRepBuilderAPI_MakeFace as Face,BRepBuilderAPI_MakePolygon as Poly
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common,BRepAlgoAPI_Cut
from OCP.BRep import BRep_Builder
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopoDS import TopoDS_Compound,TopoDS
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.STEPControl import STEPControl_Writer,STEPControl_Reader,STEPControl_AsIs
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.Message import Message,Message_Gravity
for printer in Message.DefaultMessenger_s().Printers():printer.SetTraceLevel(Message_Gravity.Message_Fail)
axis=gp_Ax1(gp_Pnt(0,0,0),gp_Dir(1,0,0))
out=Path('outputs/Gap633');out.mkdir(exist_ok=True)
for dr in ['Fluid','Blades','Stage']: (out/dr).mkdir(exist_ok=True)
def move(sh,a):
    tr=gp_Trsf();tr.SetRotation(axis,a)
    return sh.Moved(TopLoc_Location(tr))
def comp(parts):
    c=TopoDS_Compound();b=BRep_Builder();b.MakeCompound(c)
    for p in parts:b.Add(c,p)
    return c
def volume(sh):
    g=GProp_GProps();BRepGProp.VolumeProperties_s(sh,g,1.e-6,False,False);return g.Mass()
def solids(sh):
    ex=TopExp_Explorer(sh,TopAbs_SOLID)
    while ex.More():
        yield TopoDS.Solid(ex.Current());ex.Next()
def one(sh):
    b=list(solids(sh))
    assert len(b)==1,len(b)
    assert BRepCheck_Analyzer(b[0]).IsValid() and volume(b[0])>0,'invalid solid'
    return b[0]
def write(name,sh,check=True):
    path=str(out/(name+'.stp'))
    w=STEPControl_Writer()
    assert w.Transfer(sh,STEPControl_AsIs)==IFSelect_RetDone
    assert w.Write(path)==IFSelect_RetDone
    if check:
        r=STEPControl_Reader();assert r.ReadFile(path)==IFSelect_RetDone
        r.TransferRoots();re=one(r.OneShape())
        assert abs(volume(re)/volume(sh)-1)<.0001
def turn(points,a=2*pi):
    poly=Poly()
    for x,r in points:poly.Add(gp_Pnt(x,r,0))
    poly.Close()
    sh=BRepPrimAPI_MakeRevol(Face(poly.Wire()).Face(),axis,a,True).Shape()
    return move(sh,-a/2) if a<2*pi else sh
def ring(x0,x1,h0,h1,t0,t1,a=2*pi):
    return turn([(x0,h0),(x1,h1),(x1,t1),(x0,t0)],a)
def curve(pts):
    ar=HArray1_gp_Pnt(1,len(pts))
    for j,p in enumerate(pts):ar.SetValue(j+1,gp_Pnt(*p))
    g=GeomAPI_Interpolate(ar,False,1e-7);g.Perform()
    return Edge(g.Curve()).Edge()
rm=1080.92795
data=list(csv.DictReader(open(Path('outputs/blade_rows.csv'),encoding='utf-8-sig')))
def loft(row,xc,half):
    rotor=row['row'][0]=='R'
    a0,a1=[radians(float(row[k])) for k in ['metal_in_deg','metal_out_deg']]
    ax=float(row['axial_chord_mm']);c=float(row['chord_mm'])
    sections=BRepOffsetAPI_ThruSections(True,False,1e-5)
    sections.CheckCompatibility(False)
    for z in [-1,-.5,0,.5,1]:
        radius=rm+half*z
        delta=atan(tan(a0)-(radius-rm)*pi*.1/196.43754)-a0 if rotor else atan(tan(a0)*(radius/rm)**(-.5))-a0
        edges=[]
        for sign in [1,-1]:
            pts=[]
            for j in range(33):
                f=.5*(1-cos(pi*j/32))
                m0,m1=tan(a0),tan(a1)
                slope=atan(m0+(m1-m0)*f)
                t=.5*c*(.2969*sqrt(f)-.126*f-.3516*f*f+.2843*f**3-.1036*f**4)
                # small finite TE for meshing, 0.6% chord
                t+=.003*c*f**5
                dx=ax*(f-.5)-sign*t*sin(slope)
                dy=ax*(m0*f+(m1-m0)*f*f/2-(m0+m1)/4)+sign*t*cos(slope)
                x=xc+dx*cos(delta)-dy*sin(delta)
                angle=(dy*cos(delta)+dx*sin(delta))/radius
                pts.append((x,radius if abs(z)==1 else radius*cos(angle),radius*sin(angle)))
            edges.append(pts)
        wire=Wire()
        wire.Add(curve(edges[0]))
        wire.Add(Edge(gp_Pnt(*edges[0][-1]),gp_Pnt(*edges[1][-1])).Edge())
        wire.Add(curve(edges[1][::-1]))
        sections.AddWire(wire.Wire())
    sections.Build()
    return one(sections.Shape())

from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.BRepTools import BRepTools
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.collections import List_TopoDS_Shape as TopTools_ListOfShape
def fuse(sh,tools):
    a=TopTools_ListOfShape();a.Append(sh);b=TopTools_ListOfShape()
    for t in tools:b.Append(t)
    f=BRepAlgoAPI_Fuse();f.SetArguments(a);f.SetTools(b);f.SetNonDestructive(True);f.Build()
    return f.Shape()
def read(name):
    rd=STEPControl_Reader();assert rd.ReadFile(str(out/(name+'.stp')))==IFSelect_RetDone
    rd.TransferRoots();return rd.OneShape()
gaps=list(csv.DictReader(open('outputs/spacing/gaps.csv',encoding='utf-8-sig')))
zones=list(csv.DictReader(open('outputs/CAD/zones.csv')))
centers=[float(zones[0]['x_out'])/2]+[float(a['downstream_center_mm']) for a in gaps]
X=[0]+[float(z['x_out'])+sum(float(i['downstream_shift_mm']) for i in gaps[max(0,n-1):n+1])/2 for n,z in enumerate(zones)]
X[-1]=float(zones[-1]['x_out'])+float(gaps[-1]['downstream_shift_mm'])
h=[float(zones[0]['hub_in'])]+[float(z['hub_out']) for z in zones]
t=[float(zones[0]['tip_in'])]+[float(z['tip_out']) for z in zones]
L=X[-1]
# Drum and two hollow journals, integral end webs.
def drum():
    return one(turn(list(zip(X,h))+[(L,h[-1]-20),(L,350),(L+240,350),(L+240,210),(L-60,210),(L-60,h[-1]-70)]+[(X[i],h[i]-40) for i in range(29,0,-1) if 60<X[i]<L-60]+[(60,h[0]-25),(60,210),(-240,210),(-240,350),(0,350)]))
def casing():
    return one(turn(list(zip(X,t))+[(x,y+30) for x,y in reversed(list(zip(X,t)))]))
def blade(n):
    r=data[n];a,b=X[n:n+2];u,v=h[n:n+2];p,q=t[n:n+2]
    gap=min(1.5,.008*min(p-u,q-v))
    raw=loft(r,centers[n],(p-u)*.57+4)
    if n%2:u+=gap;v+=gap
    else:p-=gap;q-=gap
    sh=one(BRepAlgoAPI_Common(raw,ring(a,b,u,v,p,q)).Shape())
    return sh,gap
def row(n):
    name=data[n]['row'];N=int(data[n]['count']);sh,gap=blade(n)
    write('Blades/'+name,sh)
    box=Bnd_Box();BRepBndLib.AddOptimal_s(sh,box,False,False)
    print(name,box.CornerMin().X(),box.CornerMax().X(),gap,flush=True)
    assert X[n]<box.CornerMin().X()<box.CornerMax().X()<X[n+1]
    BRepTools.Write_s(sh,'work/'+name+'.brep')
def test(n):
    from OCP.TopoDS import TopoDS_Shape
    name=data[n]['row'];N=int(data[n]['count']);sh=TopoDS_Shape()
    BRepTools.Read_s(sh,'work/'+name+'.brep',BRep_Builder())
    a,b=X[n:n+2];u,v=(t if n%2 else h)[n:n+2]
    blank=ring(a,b,u,v,u+30,v+30) if n%2 else ring(a,b,u-40,v-40,u,v)
    start=time.time()
    block=fuse(blank,[move(sh,i*2*pi/N) for i in range(N)])
    print('fused',name,len(list(solids(block))),time.time()-start,flush=True)
    BRepTools.Write_s(block,'work/block'+name+'.brep')
    print('validated',name,BRepCheck_Analyzer(block).IsValid(),time.time()-start,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='rows':
        for n in range(30):row(n)
        write('Hub',drum());write('Casing',casing())
        with open(out/'zones.csv','w') as f:
            print('row,count,x_center_mm',file=f)
            for i,r in enumerate(data):print(r['row'],r['count'],centers[i],sep=',',file=f)
    if sys.argv[1]=='test':
        for n in sys.argv[2:]:test(int(n))
