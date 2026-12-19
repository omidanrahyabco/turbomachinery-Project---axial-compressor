from solid633 import *
def check(sh):
    print('solids',len(list(solids(sh))),flush=True)
    s0=next(solids(sh));print('shells',len(list(visit(s0,TopAbs_SHELL,TopoDS.Shell))),'faces',len(list(faces(s0))),flush=True)
    print('valid',BRepCheck_Analyzer(s0).IsValid(),flush=True)
    print('actual mm3',volume(s0),flush=True)
    print('expected mm3',volume(br('lock'))+sum(int(r['count'])*volume(br(r['row'])) for r in data),flush=True)
if sys.argv[1]=='brep':check(br('single'))
else:
    rd=STEPControl_Reader()
    assert rd.ReadFile(str(out/'Locked633.stp'))==IFSelect_RetDone
    print('read',rd.NbRootsForTransfer(),flush=True)
    rd.TransferRoots()
    check(rd.OneShape())
