from geometry import *
from OCP.TopLoc import TopLoc_Location
from OCP.Interface import Interface_Static
def ring(s,n):
 bb=BRep_Builder();group=TopoDS_Compound();bb.MakeCompound(group)
 for i in range(n):
  tr=gp_Trsf();tr.SetRotation(axis,i*2*pi/n)
  bb.Add(group,s.Moved(TopLoc_Location(tr)))
 return group
def full(test=False):
 bb=BRep_Builder();out=TopoDS_Compound();bb.MakeCompound(out);N=0
 STEPControl_Writer()
 Interface_Static.SetIVal_s("write.step.assembly",1)
 for x in M._read(M.GEOM):
  s=read('CAD/'+x['row']+'.stp')
  n=int(x['count']);N+=n
  bb.Add(out,ring(s,n))
  if test:break
 path='results/first_ring_check.stp' if test else 'CAD/Final4_blading.stp'
 write(out,path)
 print('bytes',Path(path).stat().st_size,flush=True)
 check=read(path)
 assert len(list(parts(check,TopAbs_SOLID)))==N
 print('PASSED',N)
if __name__=='__main__':full('--test' in sys.argv)
