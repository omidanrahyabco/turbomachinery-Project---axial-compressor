from pathlib import Path
import os
os.chdir('Design7')
exec(Path('geometry.py').read_text().split(" path='CAD/")[0]+' return sh\n')
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.TopAbs import TopAbs_FACE
out=Path('../RunR2')
for bc in [dict(point=name,**next(r for r in M._read('cfd/BC_'+name+'.csv') if r['row']=='R2')) for name in ['iso','tehran_hot']]:
 if bc['point'] not in ['iso','tehran_hot']:continue
 d=out/bc['point'];d.mkdir(exist_ok=True)
 row=M.load_rows(span_scale=json.load(open('results/calibration.json'))['span_scale'])[3]
 row.clearance_cold=float(bc['hot_gap_mm'])/1000
 blade=build(row)
 x0=row.x_mm;ax=row.cx*1000;x1=x0-ax/2;x2=x0+ax/2
 h1,h2,t1,t2=[v*1000 for v in (row.r_hub_in,row.r_hub_out,row.r_tip_in,row.r_tip_out)]
 a=x1-65;b=x2+65
 poly=BRepBuilderAPI_MakePolygon()
 for x,r in [(a,h1),(x1,h1),(x2,h2),(b,h2),(b,t2),(x2,t2),(x1,t1),(a,t1)]:poly.Add(gp_Pnt(x,0,r))
 poly.Close()
 ann=BRepPrimAPI_MakeRevol(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),axis).Shape()
 loft=BRepOffsetAPI_ThruSections(True,False,1e-6);loft.CheckCompatibility(False);loft.SetMaxDegree(5)
 for j in range(17):
  x=a+(b-a)*j/16;th=-.00084*(x-x0)+.00000125*(x-x0)**2-.012
  pol=BRepBuilderAPI_MakePolygon()
  for r,s in [(650,-1),(1500,-1),(1500,1),(650,1)]:
   t=th+s*pi/50;pol.Add(gp_Pnt(x,r*cos(t),r*sin(t)))
  pol.Close();loft.AddWire(pol.Wire())
 loft.Build()
 passage=BRepAlgoAPI_Common(ann,loft.Shape()).Shape()
 fluid=BRepAlgoAPI_Cut(passage,blade).Shape()
 solid,=list(parts(fluid,TopAbs_SOLID))
 print('volume',volume(solid),volume(passage),volume(blade),flush=True)
 assert abs(volume(passage)-volume(solid)-volume(blade))<volume(blade)*.0002
 assert BRepCheck_Analyzer(solid).IsValid()
 write(solid,str(d/'passage.stp'))
 ss=read(str(d/'passage.stp'));assert BRepCheck_Analyzer(ss).IsValid()
 faces=[]
 for f in parts(ss,TopAbs_FACE):
  g=GProp_GProps();BRepGProp.SurfaceProperties_s(f,g);p=g.CentreOfMass()
  faces.append([p.X(),p.Y(),p.Z(),g.Mass()])
 print('faces',len(faces),[[round(x,2) for x in q] for q in faces],flush=True)
 json.dump(dict(faces=faces,bc=bc),open(d/'info.json','w'),indent=2)
