# Ansys Mechanical 2024 R2 script (run by blades_journal.wbjn through Model.SendCommand).
# One blade row: root fixed, rotation about +X, prestressed modal swept over speed (Campbell data).
# Placeholders @@...@@ are filled by the journal.
import os, math, traceback

OUT = r"@@OUT@@"
ROW = "@@ROW@@"
ROTOR = @@ROTOR@@
MAT = "@@MAT@@"
SIZE_MM = @@SIZE@@
SPEEDS = [3000.0] if ROTOR else [1.0]   # 1 rpm ~ standstill (a zero load set is not solved); last = design speed
NMODES = 8

log = open(os.path.join(OUT, ROW + "_mechanical_log.txt"), "w")
def say(t):
    log.write(str(t) + "\n"); log.flush()

def frequencies(an):
    vals = []
    try:
        rd = an.GetResultsData()
        vals = [float(v) for v in rd.ListTimeFreq]
        rd.Dispose()
    except Exception as e:
        say("GetResultsData failed: %s" % e)
    if not vals:
        path = os.path.join(an.WorkingDir, "solve.out")
        txt = open(path).read()
        i = txt.find("INDEX OF DATA SETS ON RESULTS FILE")
        for line in txt[i:].splitlines()[3:]:
            parts = line.split()
            if len(parts) >= 5 and parts[0].isdigit():
                vals.append(float(parts[1]))
            elif vals:
                break
    return vals

try:
    model = ExtAPI.DataModel.Project.Model
    an1 = model.Analyses[0]
    an2 = model.Analyses[1]
    bodies = model.Geometry.GetChildren(DataModelObjectCategory.Body, True)
    for b in bodies:
        b.Material = MAT
    say("bodies: %d, material %s" % (len(bodies), MAT))

    faces = []
    for a in ExtAPI.DataModel.GeoData.Assemblies:
        for p in a.Parts:
            for b in p.Bodies:
                for f in b.Faces:
                    faces.append(f)
    def rad(f):
        c = f.Centroid
        return math.sqrt(c[1] ** 2 + c[2] ** 2)
    # the root (hub cylinder for rotors, casing cylinder for stators) can be split into several faces
    # by the cylinder seam: take every face whose centroid lies within 20 % of the span of the extreme radius
    # (side faces have their centroid near mid-span)
    rmin = min(rad(f) for f in faces); rmax = max(rad(f) for f in faces)
    if ROTOR:
        roots = [f for f in faces if rad(f) < rmin + 0.2 * (rmax - rmin)]
    else:
        roots = [f for f in faces if rad(f) > rmax - 0.2 * (rmax - rmin)]
    root_area_mm2 = sum(f.Area for f in roots)
    say("faces: %d, root faces %s, area %.2f mm2, r=%.3f (rotor=%s)" % (len(faces), [f.Id for f in roots],
        root_area_mm2, rmin if ROTOR else rmax, ROTOR))
    sel = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    sel.Ids = [f.Id for f in roots]
    ns = model.AddNamedSelection()
    ns.Location = sel
    ns.Name = "ROOT"

    mesh = model.Mesh
    mesh.ElementOrder = ElementOrder.Quadratic
    mesh.ElementSize = Quantity("%g [mm]" % SIZE_MM)
    mesh.GenerateMesh()
    say("mesh: %d nodes, %d elements" % (mesh.Nodes, mesh.Elements))

    fs = an1.AddFixedSupport()
    fs.Location = ns
    rv = an1.AddRotationalVelocity()
    rv.DefineBy = LoadDefineBy.Components
    rv.XComponent.Output.DiscreteValues = [Quantity("0 [rad s^-1]")]
    an1.AnalysisSettings.LargeDeflection = True
    seq = an1.Solution.AddEquivalentStress()
    td = an1.Solution.AddTotalDeformation()
    rf = an1.Solution.AddForceReaction()
    rf.BoundaryConditionSelection = fs
    an2.AnalysisSettings.MaximumModesToFind = NMODES

    camp = open(os.path.join(OUT, ROW + "_campbell.csv"), "w")
    camp.write("row,rpm," + ",".join("f%d_Hz" % (k + 1) for k in range(NMODES)) + "\n")
    for rpm in SPEEDS:
        w = rpm * math.pi / 30.0
        rv.XComponent.Output.DiscreteValues = [Quantity("%.6f [rad s^-1]" % w)]
        an1.Solve(True)
        an2.Solve(True)
        f = frequencies(an2)
        say("rpm %g -> %s" % (rpm, f))
        camp.write("%s,%g,%s\n" % (ROW, rpm, ",".join("%.4f" % v for v in f[:NMODES])))
        camp.flush()
    camp.close()

    an1.Solution.EvaluateAllResults()
    st = open(os.path.join(OUT, ROW + "_static.csv"), "w")
    fr = rf.Total.Value
    st.write("row,rpm,max_von_mises,unit_stress,max_total_deformation,unit_deformation,root_reaction,unit_force,root_area_mm2,nodes,elements\n")
    st.write("%s,%g,%.6f,%s,%.6f,%s,%.6f,%s,%.4f,%d,%d\n" % (ROW, SPEEDS[-1], seq.Maximum.Value, seq.Maximum.Unit,
                                               td.Maximum.Value, td.Maximum.Unit, fr, rf.Total.Unit, root_area_mm2,
                                               mesh.Nodes, mesh.Elements))
    st.close()
    say("done")
except Exception as e:
    say("ERROR: %s" % e)
    say(traceback.format_exc())
log.close()

