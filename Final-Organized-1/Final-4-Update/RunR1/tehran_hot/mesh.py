# Ansys Meshing 2024 R2 script (sent by cfd_journal.wbjn). Classifies the passage faces, creates the named
# selections INLET, OUTLET, HUB, SHROUD, BLADE, PER1, PER2 and FLUID, sets CFD sizing / inflation and meshes.
import math, json, os, traceback
def wrap_angle(x,y): return (x+y/2.0)%y-y/2.0
CASE = r"R1"
INFO = json.loads(open(r"@@INFO@@").read())
GLOBAL_MM, BLADE_MM, FIRST_MM, LAYERS = 16.0, 5.0, 0.02, 4
log = open(r"@@LOG@@", "w")
def say(t):
    log.write(str(t) + "\n"); log.flush()
try:
    model = ExtAPI.DataModel.Project.Model
    faces, bodies = [], []
    for a in ExtAPI.DataModel.GeoData.Assemblies:
        for p in a.Parts:
            for b in p.Bodies:
                bodies.append(b)
                for f in b.Faces:
                    faces.append(f)
    say(str([(f.Id,f.Centroid[0],f.Area) for f in faces]))
    assert len(faces)==15
    scale=1000 if max(f.Area for f in faces)<1 else 1
    sel={k:[] for k in ('HUB','SHROUD','PER1','PER2','INLET','OUTLET','BLADE')}
    for f in faces:
        x,y,z=[v*scale for v in f.Centroid];r=math.hypot(y,z);a=f.Area*scale**2
        if x< -30:n='INLET'
        elif x>300:n='OUTLET'
        elif a>220000:n='PER1' if z<0 else 'PER2'
        elif r<850:n='HUB'
        elif r>1300 and a>5000:n='SHROUD'
        else:n='BLADE'
        sel[n].append(f)
    say(str({n:[f.Id for f in v] for n,v in sel.items()}))
    assert [len(sel[n]) for n in ['HUB','SHROUD','BLADE','PER1','PER2','INLET','OUTLET']]==[4,3,4,1,1,1,1]
    ns = {}
    def named(name, ids):
        s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
        s.Ids = ids
        n = model.AddNamedSelection(); n.Location = s; n.Name = name
        return s
    for n, v in sel.items():
        ns[n] = named(n, [f.Id for f in v])
    ns["FLUID"] = named("FLUID", [b.Id for b in bodies])

    mesh = model.Mesh
    mesh.PhysicsPreference = MeshPhysicsPreferenceType.CFD
    try:
        mesh.SolverPreference = MeshSolverPreferenceType.CFX
    except Exception as e:
        say("solver preference not set: %s" % e)
    mesh.ElementSize = Quantity("%g [mm]" % GLOBAL_MM)
    sz = mesh.AddSizing(); sz.Location = ns["BLADE"]; sz.ElementSize = Quantity("%g [mm]" % BLADE_MM)
    walls = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    walls.Ids = [f.Id for f in sel["BLADE"] + sel["HUB"] + sel["SHROUD"]]
    inf = mesh.AddInflation()
    inf.Location = ns["FLUID"]
    inf.BoundaryLocation = walls
    say('automatic inflation option %s' % inf.InflationOption)
    inf.MaximumLayers = LAYERS
    inf.GrowthRate = 1.2
    mesh.GenerateMesh()
    say("mesh: %d nodes, %d elements" % (mesh.Nodes, mesh.Elements))
    say("done")
except Exception as e:
    say("ERROR: %s" % e); say(traceback.format_exc())
log.close()




