"""Python 3.12 + cadquery-ocp-novtk 8.0.1.1.0, millimetres. Run in folder with blade_rows.csv."""
import sys,math,csv,time
from pathlib import Path
from math import sin,cos,pi,sqrt,tan,atan,radians,degrees
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'work/cad'))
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
out=root/'CAD';out.mkdir(exist_ok=True)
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

from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.TopAbs import TopAbs_FACE
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
def read(name):
    rd=STEPControl_Reader()
    assert rd.ReadFile(str(out/(name+'.stp')))==IFSelect_RetDone
    rd.TransferRoots()
    return rd.OneShape()
rows=list(csv.DictReader(open(out/'zones.csv')))
expected=sum(int(r['count']) for r in rows)
ann=[]
for j,row in enumerate(rows):
    sector=one(read('Fluid/'+row['row']))
    n=int(row['count'])
    ann.append(comp([move(sector,2*pi*i/n) for i in range(n)]))
    if j%2==1:
        write('Stage/Air%02d'%(j//2+1),comp(ann[-2:]),False)
write('Air360',comp(ann),False)
assert len(list(solids(read('Air360'))))==expected
print('Full air assembly',expected)
