from g633 import *
from OCP.TopoDS import TopoDS_Shape
def br(name):
    sh=TopoDS_Shape();assert BRepTools.Read_s(sh,'work/'+name+'.brep',BRep_Builder());return sh
if __name__=='__main__':
    # temporary inlet locking lug across end faces outside the blade field
    lug=BRepPrimAPI_MakeBox(gp_Pnt(-30,h[0]-15,-22),gp_Pnt(0,t[0]+15,22)).Shape()
    locked=one(fuse(lug,[drum(),casing()]))
    BRepTools.Write_s(locked,'work/lock.brep')
    print('lock',volume(locked),flush=True)
    master=fuse(locked,[br(a['row']) for a in data])
    BRepTools.Write_s(master,'work/master.brep')
    print('master',len(list(solids(master))),flush=True)
    one(master)
    print('master valid',flush=True)
