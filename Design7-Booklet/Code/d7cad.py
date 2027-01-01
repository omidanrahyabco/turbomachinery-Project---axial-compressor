from pathlib import Path
import sys,csv
sys.path.insert(0,str(Path('work/cad').resolve()))
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
repo=Path(sys.argv[1] if len(sys.argv)>1 else 'work/review')
base=repo/'Final-Organized-1'
u=base/'Final-4-Update'
d=u/'Design7'
rows={r['row']:r for r in csv.DictReader(open(d/'results/geometry.csv'))}
files=[d/("CAD/"+k+".stp") for k in rows]
with Path(__file__).with_name('cad_check.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('path solids valid xmin_mm xmax_mm vol_mm3 vol_delta_percent'.split())
 for file in files:
    rd=STEPControl_Reader();assert rd.ReadFile(str(file))==IFSelect_RetDone;rd.TransferRoots();s=rd.OneShape()
    ex=TopExp_Explorer(s,TopAbs_SOLID);n=0
    while ex.More():n+=1;ex.Next()
    if n>50:
        w.writerow([file.relative_to(repo),n,'count only']);continue
    valid=BRepCheck_Analyzer(s).IsValid()
    box=Bnd_Box();BRepBndLib.AddOptimal_s(s,box,False,False)
    v=GProp_GProps();BRepGProp.VolumeProperties_s(s,v,1.e-5,False,False)
    a=rows.get(file.stem)
    w.writerow([file.relative_to(repo),n,valid,box.CornerMin().X(),box.CornerMax().X(),v.Mass(),100*(v.Mass()/float(a['volume_mm3'])-1) if a else '']);f.flush()
    print(file.name,n,valid,flush=True)

