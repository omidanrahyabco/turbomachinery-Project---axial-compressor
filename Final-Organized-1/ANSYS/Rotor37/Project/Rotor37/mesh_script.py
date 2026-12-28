# Ansys Meshing 2024 R2 script (sent by cfd_journal.wbjn). Classifies the passage faces, creates the named
# selections INLET, OUTLET, HUB, SHROUD, BLADE, PER1, PER2 and FLUID, sets CFD sizing / inflation and meshes.
import math, json, os, traceback
def wrap_angle(x,y): return (x+y/2.0)%y-y/2.0
CASE = r"Rotor37"
INFO = json.loads(open(r"@@INFO@@").read())
GLOBAL_MM, BLADE_MM, FIRST_MM, LAYERS = 3.0, 1.1, 0.02, 4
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
    # length unit of the geometry data (m or mm)
    big = max(max(abs(c) for c in f.Centroid) for f in faces)
    k = 1000.0 if big < 10.0 else 1.0
    def cz(f): return f.Centroid[2] * k
    def cr(f): return math.hypot(f.Centroid[0], f.Centroid[1]) * k
    def ct(f): return math.atan2(f.Centroid[1], f.Centroid[0])
    def interp(z, tab):
        if z <= tab[0][0]: return tab[0][1]
        for (z0, r0), (z1, r1) in zip(tab[:-1], tab[1:]):
            if z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return tab[-1][1]
    zin, zout = INFO["z_in_mm"], INFO["z_out_mm"]
    span = INFO["r_tip_in_mm"] - INFO["r_hub_in_mm"]
    tol = 0.01 * span
    sel = {"INLET": [], "OUTLET": [], "HUB": [], "SHROUD": [], "PER1": [], "PER2": [], "BLADE": []}
    rest = []
    for f in faces:
        if abs(cz(f) - zin) < 1e-3 * (zout - zin): sel["INLET"].append(f)
        elif abs(cz(f) - zout) < 1e-3 * (zout - zin): sel["OUTLET"].append(f)
        else: rest.append(f)
    # periodic pair: equal area, centroid theta differing by one pitch
    pitch = 2 * math.pi / INFO["blades"]
    used = set()
    for i, f in enumerate(rest):
        for g in rest[i + 1:]:
            if abs(f.Area - g.Area) < 1e-4 * f.Area and abs(cz(f) - cz(g)) < 1e-3 * (zout - zin) and \
               abs(abs(wrap_angle(ct(f) - ct(g), 2 * math.pi)) - pitch) < 1e-3:
                lo, hi = (f, g) if wrap_angle(ct(g) - ct(f), 2 * math.pi) > 0 else (g, f)
                sel["PER1"].append(lo); sel["PER2"].append(hi); used.update([lo.Id, hi.Id])
    other=[f for f in rest if f.Id not in used]
    assert len(other)==5
    hub=min(other,key=cr)
    shroud=max([f for f in other if cr(f)>230],key=lambda f:f.Area)
    assert cr(hub)<190 and cr(shroud)>240 and shroud.Area>10*min(f.Area for f in other)
    sel["HUB"]=[hub];sel["SHROUD"]=[shroud]
    sel["BLADE"]=[f for f in other if f.Id not in (hub.Id,shroud.Id)]
    say(str([(f.Id,cr(f),f.Area) for f in other]))
    say("unit factor %g, faces %d: %s" % (k, len(faces), dict((n, [x.Id for x in v]) for n, v in sel.items())))
    for n in ["INLET", "OUTLET", "HUB", "SHROUD", "PER1", "PER2", "BLADE"]:
        assert sel[n], "no face for " + n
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




