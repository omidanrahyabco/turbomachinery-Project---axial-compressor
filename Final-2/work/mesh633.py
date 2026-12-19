from core633 import *
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
def mesh(name,sh,tol):
    m=BRepMesh_IncrementalMesh(sh,tol,False,.19,True)
    assert m.IsDone()
    w=StlAPI_Writer();w.ASCIIMode=False;assert w.Write(sh,'work/'+name+'.stl')
for i,r in enumerate(data):
    mesh(r['row'],br(r['row']),.25)
mesh('Hub',drum(),.32);mesh('Casing',casing(),.32)
mesh('Cut',turn(list(zip(X,t))+[(x,y+30) for x,y in reversed(list(zip(X,t)))],pi*.92),.30)
print('meshed')
