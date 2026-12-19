from join633 import *
from OCP.BRepBuilderAPI import BRepBuilderAPI_Copy
from OCP.BRepCheck import BRepCheck_Shell
from OCP.TopAbs import TopAbs_SHELL
def build(limit):
    master=next(solids(br('master')))
    shell=next(visit(master,TopAbs_SHELL,TopoDS.Shell))
    print('shell',shell.Orientation(),flush=True)
    assert shell.Orientation()==TopAbs_FORWARD
    bb=BRep_Builder();side=parents(master)
    for n,r in enumerate(data):
        f=side[n];N=int(r['count']);sh=br('proto'+r['row'])
        rf=select(n,sh);other=[a for a in faces(sh) if not a.IsSame(rf)]
        assert len(other)==4
        wire=next(wires(rf));f.Free(True)
        for j in range(1,min(N,limit)):
            ang=j*2*pi/N
            obj=move(sh,ang)
            # Copy topology to preserve a distinct pcurve on each support.
            obj=BRepBuilderAPI_Copy(obj,False,False).Shape()
            rf2=select(n,obj)
            ww=next(wires(rf2))
            for e in edges(ww):
                pc=BRep_Tool.CurveOnSurface_s(e,rf2,0.,0.)
                if pc is None:raise ValueError('pcurve')
                pc=pc.Copy()
                if n%2:pc.Mirror(gp_Ax2d(gp_Pnt2d(0,0),gp_Dir2d(1,0)))
                pc.Translate(gp_Vec2d(ang-pi/2,math.hypot(X[n+1]-X[n],t[n+1]-t[n]) if n%2 else 0))
                bb.UpdateEdge(e,pc,f,BRep_Tool.Tolerance_s(e))
            bb.Add(f,ww)
            for a in faces(obj):
                if not a.IsSame(rf2):
                    shell.Free(True);bb.Add(shell,a)
        print(n,flush=True)
    print('closed',BRepCheck_Shell(shell).Closed(),flush=True)
    return master
if __name__=='__main__':
    limit=int(sys.argv[1]);sh=build(limit)
    print('validating',flush=True)
    if limit<10:
        print('valid',BRepCheck_Analyzer(sh).IsValid(),flush=True)
        for i,f in parents(sh).items():
            if not BRepCheck_Analyzer(f).IsValid():print('bad',i)
    else:
        BRepTools.Write_s(sh,'work/single.brep')
    writer=STEPControl_Writer()
    Interface_Static.SetIVal_s('write.surfacecurve.mode',0)
    assert writer.Transfer(sh,STEPControl_AsIs)==IFSelect_RetDone
    path='work/test633.stp' if limit<10 else str(out/'Locked633.stp')
    assert writer.Write(path)==IFSelect_RetDone
    print('WROTE',path,flush=True)
