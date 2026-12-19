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
data=list(csv.DictReader(open(root/'blade_rows.csv',encoding='utf-8-sig')))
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
import subprocess
if len(sys.argv)==1:
    jobs=[subprocess.Popen([sys.executable,'-u',__file__,'worker',str(k)]) for k in range(5)]
    codes=[j.wait() for j in jobs]
    assert not any(codes),codes
def read(name):
    reader=STEPControl_Reader()
    assert reader.ReadFile(str(out/(name+'.stp')))==IFSelect_RetDone
    reader.TransferRoots()
    return one(reader.OneShape())
parts=[];mer=[];meta=[];master=[];x0=0.
for n,row in enumerate(data):
    key=row['row'];N=int(row['count']);pitch=2*pi/N
    b0,b1=[float(row[k]) for k in ['stage_in_span_mm','stage_exit_span_mm']]
    bm=(b0+b1)/2
    b0,b1=(b0,bm) if n%2==0 else (bm,b1)
    h0,h1,t0,t1=rm-b0/2,rm-b1/2,rm+b0/2,rm+b1/2
    chord=float(row['chord_mm']);length=1.36*float(row['axial_chord_mm'])+.12*chord
    x1=x0+length;xc=(x0+x1)/2
    if n==0:mer.append((x0,h0,t0))
    mer.append((x1,h1,t1))
    gap=min(1.5,.008*min(b0,b1)) if n%2==0 else 0
    if 'worker' in sys.argv and n%5!=int(sys.argv[2]):
        x0=x1
        continue
    if 'worker' in sys.argv or 'test' in sys.argv:
        print(key,'start',flush=True)
        raw=loft(row,xc,b0*.57+4)
        blade=one(BRepAlgoAPI_Common(raw,ring(x0,x1,h0,h1,t0-gap,t1-gap)).Shape())
        write('Blades/'+key,blade)
        tool=raw if not gap else one(BRepAlgoAPI_Common(raw,ring(x0,x1,h0-30,h1-30,t0-gap,t1-gap)).Shape())
        fluid=ring(x0,x1,h0,h1,t0,t1,pitch)
        for i in [0,-1,1,-2,2]:
            fluid=BRepAlgoAPI_Cut(fluid,move(tool,pitch*i)).Shape()
        fluid=one(fluid)
        write('Fluid/'+key,fluid)
        x0=x1
        if 'test' in sys.argv and n>=1:break
        continue
    blade=read('Blades/'+key)
    fluid=read('Fluid/'+key)
    blank=ring(x0,x1,h0,h1,t0,t1,pitch)
    residual=(volume(blank)-volume(fluid))/volume(blade)-1
    print(key,'check',volume(blade),volume(fluid),residual,flush=True)
    assert abs(residual)<.001
    master.append(blade)
    rowset=comp([move(blade,k*pitch) for k in range(N)])
    parts.append(rowset)
    if n%2:write('Stage/Stage%02d'%(n//2+1),comp(parts[-2:]),False)
    meta.append(dict(row=key,count=N,x_in=x0,x_out=x1,hub_in=h0,hub_out=h1,tip_in=t0,tip_out=t1,gap=gap,pitch_deg=360/N,blade_mm3=volume(blade),fluid_mm3=volume(fluid),residual=residual))
    x0=x1
    if 'test' in sys.argv and n>=1:break
if 'worker' in sys.argv or 'test' in sys.argv:sys.exit(0)
hub=one(turn([(x,h) for x,h,t in mer]+[(x,h-40) for x,h,t in reversed(mer)]))
case=one(turn([(x,t) for x,h,t in mer]+[(x,t+30) for x,h,t in reversed(mer)]))
write('Hub',hub);write('Casing',case)
write('Meridian',comp(master),False)
write('FullRotorStator',comp(parts+[hub]),False)
write('FullAssembly',comp(parts+[hub,case]),False)
with open(out/'zones.csv','w',newline='') as fp:
    writer=csv.DictWriter(fp,list(meta[0]));writer.writeheader();writer.writerows(meta)
print('COMPLETE',len(meta),x0,flush=True)
