from geometry import *
from OCP.ShapeCustom import ShapeCustom,ShapeCustom_RestrictionParameters
from OCP.GeomAbs import GeomAbs_C1
from OCP.TopAbs import TopAbs_FACE
from OCP.BRepAdaptor import BRepAdaptor_Surface
s=read('WB37D/Rotor37/passage.stp')
t=ShapeCustom.BSplineRestriction_s(s,.012,1e-5,8,95,GeomAbs_C1,GeomAbs_C1,False,False,ShapeCustom_RestrictionParameters())
for f in parts(t,TopAbs_FACE):
 a=BRepAdaptor_Surface(TopoDS.Face(f))
 if 'BSpline' in str(a.GetType()):print(a.NbUPoles(),a.NbVPoles())
write(t,'reference/rotor37_light.stp')
r=read('reference/rotor37_light.stp')
print(BRepCheck_Analyzer(r).IsValid(),volume(s),volume(r),Path('reference/rotor37_light.stp').stat().st_size)


