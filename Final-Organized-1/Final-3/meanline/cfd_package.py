"""Builds the CFX / Fluent input package from the converged meanline (Final-3/results).

Outputs (Final-3/cfd):
  BC_<point>.csv            per-row boundary and reference data (ISO and the three Tehran points)
  inlet_profiles_<point>.csv spanwise inlet profiles (11 stations) for every row
  critical_rows.csv         rows to model first, with the reason (shock / stall / choke)
  gas_<point>.csv           humid-air property table (cp, gamma, mu, k) for a CFX material or Fluent table
  geometry/M701JAC_G633_*.txt   blade sections (5 spans) and flow path as DesignModeler 3D-curve files
  geometry/Rotor37_*.txt    Rotor 37 sections, hub and shroud as DesignModeler 3D-curve files
"""
import csv, pickle, sys
from math import pi, atan, atan2, tan, cos, sin, sqrt, radians, degrees
from pathlib import Path
import numpy as np
import cantera as ct

HERE = Path(__file__).resolve().parent
F3 = HERE.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(F3 / 'inputs')); sys.path.insert(0, str(F3 / 'validation'))
import model as M
from site_conditions import SITES, derived
from gas import humid_air

RES = F3 / 'results'
OUT = F3 / 'cfd'; (OUT / 'geometry').mkdir(parents=True, exist_ok=True)
pts = pickle.load(open(RES / 'points.pkl', 'rb'))
import json
cal = json.load(open(RES / 'calibration.json'))
SPAN = cal['span_scale']
rows = M.load_rows(span_scale=SPAN)


def write(path, data):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(data[0])); w.writeheader(); w.writerows(data)


crit = {}
for name, p in pts.items():
    comp, gaps = p['comp'], p['gaps']
    bc, prof = [], []
    for row, d in zip(rows, comp['rows']):
        rpm = 3000 if row.rotor else 0
        alpha = degrees(atan2(d['ct1'], d['cx1']))
        gap = gaps.get(row.name, 0.0)
        tags = []
        if d['Mtip'] > 1.0 or d['M1'] > 1.0:
            tags.append('supersonic relative inflow (shock)')
        if d['DF'] > 0.5 or d['Deq'] > 1.9 or (d['inc'] - d['istar']) > 5:
            tags.append('high loading (stall-critical)')
        if d['mflux_margin'] < 0.03:
            tags.append('near choke')
        if row.name != 'IGV' and gap < 0.2e-3:
            tags.append('hot gap < 0.2 mm (rub risk)')
        rec = dict(row=row.name, frame='rotating' if row.rotor else 'stationary', rpm=rpm, blades=row.count,
                   sector_deg=360 / row.count, mdot_passage_kg_s=p['m_air'] / row.count,
                   Pt_in_Pa=d['pt1'], Tt_in_K=d['Tt1'], Cx_in_m_s=d['cx1'], Ctheta_in_m_s=d['ct1'],
                   alpha_abs_in_deg=alpha, dir_axial=cos(radians(alpha)), dir_theta=sin(radians(alpha)), dir_radial=0.0,
                   p_static_out_Pa=d['p2'], Pt_out_Pa=d['pt2'], Tt_out_K=d['Tt2'],
                   r_hub_in_mm=row.r_hub_in * 1e3, r_tip_in_mm=row.r_tip_in * 1e3,
                   r_hub_out_mm=row.r_hub_out * 1e3, r_tip_out_mm=row.r_tip_out * 1e3,
                   hot_gap_mm=gap * 1e3, gap_location='tip (casing)' if row.rotor else ('hub (drum)' if row.name != 'IGV' else '-'),
                   M1rel_mean=d['M1'], M1rel_tip=d['Mtip'], supersonic_span_frac=d['sup_frac'],
                   incidence_deg=d['inc'], incidence_minus_ref_deg=d['inc'] - d['istar'], deviation_deg=d['dev'],
                   DF=d['DF'], DeHaller=d['DH'], Deq=d['Deq'], loss_coeff=d['omega'], loss_shock=d['w_shock'],
                   Re_chord=d['Re'], choke_mass_flux_margin=d['mflux_margin'], flags='; '.join(tags))
        bc.append(rec)
        if tags:
            crit.setdefault(row.name, {})[name] = '; '.join(tags)
        rr = np.linspace(row.r_hub_in, row.r_tip_in, 11)
        for r_ in rr:
            ct_r = d['ct1'] * (M.RM / r_) ** 0.5 if row.name != 'R1' or True else d['ct1']
            a = degrees(atan2(ct_r, d['cx1']))
            u = 3000 * pi / 30 * r_ if row.rotor else 0.0
            prof.append(dict(row=row.name, span_frac=(r_ - rr[0]) / (rr[-1] - rr[0]), r_mm=r_ * 1e3, Pt_Pa=d['pt1'],
                             Tt_K=d['Tt1'], Cx_m_s=d['cx1'], Ctheta_m_s=ct_r, alpha_abs_deg=a,
                             beta_rel_deg=degrees(atan2(ct_r - u, d['cx1'])),
                             M_rel=sqrt(d['cx1'] ** 2 + (ct_r - u) ** 2) / sqrt(1.4 * 287.0 * d['T1'])))
    write(OUT / f'BC_{name}.csv', bc)
    write(OUT / f'inlet_profiles_{name}.csv', prof)

order = [r.name for r in rows]
write(OUT / 'critical_rows.csv', [dict(row=k, **{pt: v.get(pt, '') for pt in pts}) for k, v in
                                  sorted(crit.items(), key=lambda kv: order.index(kv[0]))])

# gas tables (cp, gamma, viscosity, conductivity) from Cantera mixture-averaged transport
sol = ct.Solution('gri30.yaml')
sol.transport_model = 'mixture-averaged'
for name in pts:
    X = humid_air(derived(SITES[name])['x_vapour'])
    tab = []
    for T in range(240, 921, 10):
        sol.TPX = T, 101325, X
        tab.append(dict(T_K=T, cp_J_kgK=sol.cp_mass, gamma=sol.cp_mass / sol.cv_mass, mu_Pa_s=sol.viscosity,
                        k_W_mK=sol.thermal_conductivity, molar_mass_kg_kmol=sol.mean_molecular_weight))
    write(OUT / f'gas_{name}.csv', tab)

# ------------------------------------------------------------- geometry curves (DesignModeler 3D-curve format)
br = list(csv.DictReader(open(F3.parent / 'Final-2' / 'outputs' / 'blade_rows.csv', encoding='utf-8-sig')))
zg = {r['row']: float(r['x_center_mm']) for r in csv.DictReader(open(F3.parent / 'Final-2' / 'outputs' / 'Gap633' / 'zones.csv'))}
rm = M.RM * 1e3
for b, row in zip(br, rows[1:]):
    a0, a1 = radians(float(b['metal_in_deg'])), radians(float(b['metal_out_deg']))
    ax, c = float(b['axial_chord_mm']), float(b['chord_mm'])
    rotor = b['row'][0] == 'R'
    xc = zg[b['row']]
    rh = 0.5 * (row.r_hub_in + row.r_hub_out) * 1e3
    rt = 0.5 * (row.r_tip_in + row.r_tip_out) * 1e3
    lines = []
    for gi, frac in enumerate([0.0, 0.25, 0.5, 0.75, 1.0], start=1):
        radius = rh + frac * (rt - rh)
        delta = atan(tan(a0) - (radius - rm) * pi * .1 / 196.43754) - a0 if rotor else atan(tan(a0) * (radius / rm) ** -.5) - a0
        pid = 0
        for sign in (1, -1):
            js = range(33) if sign == 1 else range(32, -1, -1)
            for j in js:
                f = .5 * (1 - cos(pi * j / 32))
                m0, m1 = tan(a0), tan(a1)
                slope = atan(m0 + (m1 - m0) * f)
                t = .5 * c * (.2969 * sqrt(f) - .126 * f - .3516 * f * f + .2843 * f ** 3 - .1036 * f ** 4) + .003 * c * f ** 5
                dx = ax * (f - .5) - sign * t * sin(slope)
                dy = ax * (m0 * f + (m1 - m0) * f * f / 2 - (m0 + m1) / 4) + sign * t * cos(slope)
                x = xc + dx * cos(delta) - dy * sin(delta)
                ang = (dy * cos(delta) + dx * sin(delta)) / radius
                pid += 1
                lines.append(f'{gi} {pid} {x:.5f} {radius*cos(ang):.5f} {radius*sin(ang):.5f}')
    (OUT / 'geometry' / f'M701JAC_G633_{b["row"]}_sections.txt').write_text(
        '# DesignModeler 3D curve: group point x y z (mm), axis = +X; groups 1..5 = 0,25,50,75,100 % span\n'
        '# Same section law as Final-2/work/g633.py (CAD twist rule). Hub/tip radii from the calibrated meanline flow path.\n'
        + '\n'.join(lines) + '\n')
fp = ['# DesignModeler 3D curve: group 1 = hub, group 2 = casing, points (x, r, 0) in mm; meanline flow path with span scale %.6f' % SPAN]
for gi, key in [(1, 'hub'), (2, 'tip')]:
    pid = 0
    for row in rows[1:]:
        for side in ('in', 'out'):
            pid += 1
            r_ = getattr(row, f'r_{key}_{side}') * 1e3
            x_ = zg[row.name] + (-0.5 if side == 'in' else 0.5) * row.cx * 1e3
            fp.append(f'{gi} {pid} {x_:.4f} {r_:.4f} 0.0')
(OUT / 'geometry' / 'M701JAC_G633_flowpath.txt').write_text('\n'.join(fp) + '\n')

# Rotor 37
from rotor37_geometry import parse
g = parse()
lines = ['# DesignModeler 3D curve: Rotor 37 (NASA MERIDL file), mm, axis +X; group k = radial cut k (hub to tip), pressure+suction closed loop']
for k in range(g['R'].shape[0]):
    Z, R, T1, T2 = g['Z'][k], g['R'][k], g['T1'][k], g['T2'][k]
    pid = 0
    for th, idx in [(T1, range(len(Z))), (T2, range(len(Z) - 1, -1, -1))]:
        for i in idx:
            pid += 1
            lines.append(f'{k+1} {pid} {Z[i]*1e3:.5f} {R[i]*cos(th[i])*1e3:.5f} {R[i]*sin(th[i])*1e3:.5f}')
(OUT / 'geometry' / 'Rotor37_blade_sections.txt').write_text('\n'.join(lines) + '\n')
hs = ['# DesignModeler 3D curve: Rotor 37 hub (group 1) and shroud (group 2), points (x, r, 0) mm']
for gi, (z, r) in [(1, g['hub']), (2, g['tip'])]:
    for i, (zz, rr_) in enumerate(zip(z, r), start=1):
        hs.append(f'{gi} {i} {zz*1e3:.5f} {rr_*1e3:.5f} 0.0')
(OUT / 'geometry' / 'Rotor37_hub_shroud.txt').write_text('\n'.join(hs) + '\n')
print('CFD package written to', OUT)
