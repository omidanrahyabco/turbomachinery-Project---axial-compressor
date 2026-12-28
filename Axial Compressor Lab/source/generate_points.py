"""Recreate points.json from the project's Final-4 model and reference tables."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "Final-Organized-1" / "Final-4"
sys.path[:0] = [str(ROOT / "meanline"), str(ROOT / "inputs")]

import model
from gas import air
from site_conditions import SITES, derived


def read(name):
    with (ROOT / (name + ".csv")).open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def numeric(row):
    return {k: float(v) for k, v in row.items() if k not in ("model", "row") and v}


keys = (
    "cx1 cx2 ct1 ct2 U W1 W2 M1 M1_abs Mtip beta1 beta2 inc dev DF DH omega "
    "T1 p1 T2 p2 Tt1 Tt2 pt1 pt2 rho1 Re mflux_margin sigma"
).split()
cal = json.loads((ROOT / "results/calibration.json").read_text(encoding="utf8"))
rows = model.load_rows(span_scale=cal["span_scale"])
settings = model.Settings(dev_offset=cal["dev_offset"])
blades = read("inputs/blade_thickness")
geometry = []
for row, blade in zip(read("results/geometry"), blades, strict=True):
    assert row["row"] == blade["row"]
    geometry.append(numeric(row) | numeric(blade))

sites = []
for point in read("results/performance_summary"):
    name = point["point"]
    inlet = derived(SITES[name])
    gas = air(inlet["x_vapour"])
    gaps = {r["row"]: r for r in read("results/all_clearances") if r["point"] == name}
    hot = {key: float(r["hot_mm"]) / 1000 for key, r in gaps.items()}
    thermal = []
    for blade in blades:
        r = gaps[blade["row"]]
        thermal.append([r["blade_material"], float(r["T_blade_C"]), float(r["hot_mm"])])
    data = {}
    for sample in read("results/speedlines"):
        rpm = int(sample["rpm"])
        if sample["point"] != name or rpm < 2700:
            continue
        mass = float(sample["mdot"])
        result = model.run_compressor(
            gas, rows, mass, inlet["T_K"], inlet["p_Pa"], rpm, settings, hot
        )
        assert abs(result["PR"] - float(sample["PR"])) < 0.001
        values = [mass, result["PR"], result["eta_is"], result["eta_p"], result["work"]]
        values.extend(round(float(r[k]), 6) for r in result["rows"][1:] for k in keys)
        data.setdefault(rpm, []).append(values)

    # Preserve the converged thermal-loop solution at the reference point.
    mass = float(point["air_kg_s"])
    line = data[3000]
    ref = min(range(len(line)), key=lambda i: abs(line[i][0] - mass))
    assert abs(line[ref][0] - mass) < 1e-5
    values = [float(point[k]) for k in ("air_kg_s", "PR", "eta_is", "eta_p")]
    values.append(float(point["W_comp_MW"]) * 1e6 / mass)
    values.extend(float(r[k]) for r in read("results/rows_" + name)[1:] for k in keys)
    line[ref] = values
    sites.append(dict(temp=round(inlet["T_K"] - 273.15, 1), pressure=inlet["p_Pa"],
                      name=name, gasR=gas.R, data=data, ref=ref, thermal=thermal))

payload = dict(keys=keys, sites=sorted(sites, key=lambda s: s["temp"]), geometry=geometry)
(HERE / "points.json").write_text(json.dumps(payload, allow_nan=False, separators=(",", ":")))
