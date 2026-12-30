"""Generate and check cold-build blade solids. All dimensions in mm, axis +X."""
from math import *
from pathlib import Path
import sys,csv,json
sys.path.insert(0,'meanline')
import model as M
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax1,gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace,BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.collections import HArray1_gp_Pnt as TColgp_HArray1OfPnt
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_VERTEX
from OCP.TopoDS import TopoDS,TopoDS_Compound
from OCP.BRep import BRep_Tool,BRep_Builder
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
axis=gp_Ax1(gp_Pnt(),gp_Dir(1,0,0))
def save(path,rows):
 with open(path,'w',newline='') as f:
  w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
def parts(sh,kind):
 e=TopExp_Explorer(sh,kind)
 while e.More():
  yield e.Current();e.Next()
def write(sh,path):
 w=STEPControl_Writer();assert w.Transfer(sh,STEPControl_AsIs)==IFSelect_RetDone
 assert w.Write(str(path))==IFSelect_RetDone
def read(path):
 r=STEPControl_Reader();assert r.ReadFile(str(path))==IFSelect_RetDone
 r.TransferRoots();return r.OneShape()
def volume(sh):
 g=GProp_GProps();BRepGProp.VolumeProperties_s(sh,g);return g.Mass()
def edge(pts):
 a=TColgp_HArray1OfPnt(1,len(pts))
 for i,p in enumerate(pts):a.SetValue(i+1,gp_Pnt(*p))
 c=GeomAPI_Interpolate(a,False,1e-8);c.Perform()
 return BRepBuilderAPI_MakeEdge(c.Curve()).Edge()
def wire(pts):
 w=BRepBuilderAPI_MakeWire()
 w.Add(edge(pts[:49]));w.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(*pts[48]),gp_Pnt(*pts[49])).Edge());w.Add(edge(pts[49:]))
 return w.Wire()
def build(row,extension=0.2):
 name=row.name
 a,b=radians(row.k1),radians(row.k2)
 c,ax,x0=row.chord*1000,row.cx*1000,row.x_mm
 x1,x2=x0-ax/2,x0+ax/2
 gap=row.clearance_cold*1000
 h1,h2,t1,t2=[v*1000 for v in (row.r_hub_in,row.r_hub_out,row.r_tip_in,row.r_tip_out)]
 lo,hi=(0,gap) if row.rotor else (gap,0)
 def wall(x):
  u=min(1,max(0,(x-x1)/ax))
  return h1+(h2-h1)*u+lo,t1+(t2-t1)*u-hi
 def point(f,sign,r,flat=False):
  u=(r-(h1+h2)/2-lo)/((t1+t2-h1-h2)/2-gap)
  tc=row.tc_hub+(row.tc_tip-row.tc_hub)*u
  m,n=tan(a),tan(b);slope=atan(m+(n-m)*f)
  delta=(atan(m-(r-M.RM*1000)*pi*.1/196.43754) if row.rotor else atan(m*(r/(M.RM*1000))**-.5))-a
  t=5*tc*c*(.2969*sqrt(f)-.126*f-.3516*f*f+.2843*f**3-.1036*f**4)+.003*c*f**5
  dx=ax*(f-.5)-sign*t*sin(slope)
  dy=ax*(m*f+(n-m)*f*f/2-(m+n)/4)+sign*t*cos(slope)
  x=x0+dx*cos(delta)-dy*sin(delta)
  y=dy*cos(delta)+dx*sin(delta)
  return (x,r if flat else r*cos(y/r),r*sin(y/r))
 params=[(.5*(1-cos(pi*j/48)),s) for s in [1,-1] for j in (range(49) if s==1 else range(48,-1,-1))]
 loft=BRepOffsetAPI_ThruSections(True,False,1e-6);loft.CheckCompatibility(False);loft.SetMaxDegree(4)
 low=min(h1,h2)+lo;high=max(t1,t2)-hi;L=high-low
 for i in range(-2,13):
  rad=low+i*L/10 if 0<=i<=10 else (low-extension*L*abs(i)/2 if i<0 else high+extension*L*(i-10)/2)
  loft.AddWire(wire([point(f,s,rad,i in (-2,12)) for f,s in params]))
 loft.Build();assert loft.IsDone()
 poly=BRepBuilderAPI_MakePolygon()
 for x,j in [(x1-ax,0),(x1,0),(x2,0),(x2+ax,0),(x2+ax,1),(x2,1),(x1,1),(x1-ax,1)]:
  dx=0
  if name in ('S11','S12','S13','S14','S15') and j==0 and x in (x1,x2):dx={.20:0,.28:-.02,.15:-.02,.32:.02,.23:-.01,.19:-.025}[extension]
  if name in ('S13','S14','S15') and j==0 and x in (x1,x2):dx={.20:-.04,.28:-.042,.15:.04,.32:.042,.23:-.035,.19:-.045}[extension]
  if name=='R15' and x in (x1,x2):dx={.20:.035,.28:-.035,.15:.04,.32:-.04,.23:.015,.19:-.015}[extension]
  poly.Add(gp_Pnt(x+dx,0,wall(x)[j]))
 poly.Close();tool=BRepPrimAPI_MakeRevol(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),axis).Shape()
 cut=BRepAlgoAPI_Common(loft.Shape(),tool);cut.SetFuzzyValue(0.0001 if name=="S11" else 1e-7);cut.Build();assert cut.IsDone()
 sh,=list(parts(cut.Shape(),TopAbs_SOLID))
 assert BRepCheck_Analyzer(sh).IsValid(),name
 path='CAD/'+name+'.stp';write(sh,path);re=read(path)
 solid,=list(parts(re,TopAbs_SOLID))
 assert BRepCheck_Analyzer(solid).IsValid(),name
 vol=volume(solid);err=abs(vol/volume(sh)-1);assert vol>0 and err<1e-4
 tr=gp_Trsf();tr.SetRotation(axis,2*pi/row.count)
 nbr=BRepBuilderAPI_Transform(solid,tr,True).Shape()
 dist=BRepExtrema_DistShapeShape(solid,nbr).Value();assert dist>.01
 box=Bnd_Box();BRepBndLib.AddOptimal_s(solid,box,False,False)
 xmin,xmax=box.CornerMin().X(),box.CornerMax().X()
 dd=[]
 for v in parts(solid,TopAbs_VERTEX):
  p=BRep_Tool.Pnt_s(TopoDS.Vertex(v));r=hypot(p.Y(),p.Z());hh,tt=wall(p.X())
  dd.append((r-hh,tt-r))
 de=max(abs(min(d[j] for d in dd)) for j in (0,1))
 assert de<.002,(name,de)
 lines=['# Final-4 cold blade, +X axis, mm. group point x y z. TE closed by segment']
 for j in range(11):
  for idx,(f,s) in enumerate(params):
   r=(low+high)/2
   for _ in range(18):
    x=point(f,s,r)[0];l,h=wall(x);r=l+(h-l)*j/10
   x,y,z=point(f,s,r)
   lines.append(f'{j+1} {idx+1} {x:.7f} {y:.7f} {z:.7f}')
 (Path('cfd/geometry')/(name+'_sections.txt')).write_text('\n'.join(lines)+'\n')
 return solid,dict(row=name,count=row.count,tc_hub=row.tc_hub,tc_mid=row.tc,tc_tip=row.tc_tip,cold_mm=gap,x_in=x1,x_out=x2,hub_in=h1,hub_out=h2,tip_in=t1,tip_out=t2,xmin=xmin,xmax=xmax,adjacent_blade_mm=dist,vertex_radial_error_mm=de,volume_mm3=vol,relative_volume_error=err)
if __name__=='__main__':
 Path('cfd/geometry').mkdir(exist_ok=True,parents=True)
 scale=json.load(open('results/calibration.json'))['span_scale']
 allrows=M.load_rows(span_scale=scale)[1:]
 res=[];bb=BRep_Builder();assembly=TopoDS_Compound();bb.MakeCompound(assembly)
 flow=['# group point axial_mm radius_mm 0']
 cache={x['row']:{k:float(v) if v and k!='row' else v for k,v in x.items()} for x in M._read('results/geometry.csv')} if '--resume' in sys.argv else {}
 for row in allrows:
  print('BUILD',row.name,flush=True)
  if '--resume' in sys.argv and row.name in cache:
   d=cache[row.name];sh=read('CAD/'+row.name+'.stp')
  else:
   for ext in ([.15,.32,.23] if row.name=='S11' else [.20,.28,.15,.32,.23,.19]):
    try:
     sh,d=build(row,ext)
     break
    except Exception as error:
     print('retry',row.name,ext,repr(error),flush=True)
   else: raise RuntimeError(row.name)
  bb.Add(assembly,sh)
  d['previous_axial_mm']=d['xmin']-res[-1]['xmax'] if res else ''
  if res: assert d['previous_axial_mm']>0
  res.append(d);save('results/geometry.csv',res)
 for j,k in enumerate(('hub','tip'),1):
  for i,d in enumerate(res):
   for side,num in [('in',1),('out',2)]:
    flow.append(f"{j} {2*i+num} {d['x_'+side]:.8f} {d[k+'_'+side]:.8f} 0")
 Path('cfd/geometry/flowpath.txt').write_text('\n'.join(flow)+'\n')
 write(assembly,'CAD/Final4_one_per_row.stp')
 assert len(list(parts(read('CAD/Final4_one_per_row.stp'),TopAbs_SOLID)))==30
 print('PASS',flush=True)




