"""TurboGrid curve files (hub.curve, shroud.curve, profile.curve) for every M701JAC row and Rotor 37.

Coordinates: Cartesian, millimetres, rotation axis = +Z (TurboGrid default), z = axial position.
M701JAC rows use the calibrated meanline flow path (span scale from results/calibration.json) and the
G633 section law (Final-2/work/g633.py); profiles are written at 7 radii from -3 % to 103 % span so
that they cut through hub and shroud. Each profile is preceded by a '#Profile n' line.
Output: Final-4/cfd/turbogrid/<row>/{hub,shroud,profile}.curve and machine_data.csv
"""
import csv, json, sys
from math import pi, atan, tan, cos, sin, sqrt, radians
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
F3 = HERE.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(F3 / 'validation'))
import model as M

cal = json.load(open(F3 / 'results' / 'calibration.json'))
rows = M.load_rows(span_scale=cal['span_scale'])
br={r['row']:r for r in M._read(M.GEOM)}
zc={n:float(b['x_center_mm']) for n,b in br.items()}
gaps = {r['row']: float(r['hot_gap_mm']) for r in csv.DictReader(open(F3 / 'cfd' / 'BC_iso.csv'))}
OUT = F3 / 'cfd' / 'turbogrid'
rm = M.RM * 1e3


def section(b, radius, xc,tc):
    a0, a1 = radians(float(b['metal_in_deg'])), radians(float(b['metal_out_deg']))
    ax, c = float(b['axial_chord_mm']), float(b['chord_mm'])
    rotor = b['row'][0] == 'R'
    delta = atan(tan(a0) - (radius - rm) * pi * .1 / 196.43754) - a0 if rotor else atan(tan(a0) * (radius / rm) ** -.5) - a0
    pts = []
    for sign, js in ((1, range(49)), (-1, range(48, 0, -1))):      # closed loop LE->TE (side 1) -> LE (side 2)
        for j in js:
            f = .5 * (1 - cos(pi * j / 48))
            m0, m1 = tan(a0), tan(a1)
            slope = atan(m0 + (m1 - m0) * f)
            t = 5*tc * c * (.2969 * sqrt(f) - .126 * f - .3516 * f * f + .2843 * f ** 3 - .1036 * f ** 4) + .003 * c * f ** 5
            dx = ax * (f - .5) - sign * t * sin(slope)
            dy = ax * (m0 * f + (m1 - m0) * f * f / 2 - (m0 + m1) / 4) + sign * t * cos(slope)
            x = xc + dx * cos(delta) - dy * sin(delta)
            th = (dy * cos(delta) + dx * sin(delta)) / radius
            pts.append((radius * cos(th), radius * sin(th), x))
    return pts


def wcurve(path, pts):
    path.write_text('\n'.join(f'{x:.6f} {y:.6f} {z:.6f}' for x, y, z in pts) + '\n')


md = []
for row in rows[1:]:
    b = br[row.name]
    d = OUT / row.name; d.mkdir(parents=True, exist_ok=True)
    xc = zc[row.name]
    cx = row.cx * 1e3
    zin, zout = xc - 0.5 * cx, xc + 0.5 * cx
    # meridional lines: straight between row inlet/outlet radii, extended 0.6 axial chord each side
    zs = np.unique(np.r_[np.linspace(zin - 0.6 * cx, zout + 0.6 * cx, 41),zin,zout])
    def r_of(z, key):
        r0, r1 = getattr(row, f'r_{key}_in') * 1e3, getattr(row, f'r_{key}_out') * 1e3
        return r0 + (r1 - r0) * min(1,max(0,(z - zin) / (zout - zin)))
    wcurve(d / 'hub.curve', [(r_of(z, 'hub'), 0.0, z) for z in zs])
    wcurve(d / 'shroud.curve', [(r_of(z, 'tip'), 0.0, z) for z in zs])
    rh, rt = r_of(xc, 'hub'), r_of(xc, 'tip')
    lines = []
    for k, fr in enumerate([-0.03, 0.15, 0.35, 0.5, 0.65, 0.85, 1.03], start=1):
        h=min(row.r_hub_in,row.r_hub_out)*1e3
        r=h+fr*(max(row.r_tip_in,row.r_tip_out)*1e3-h)
        tc=row.tc_hub+(row.tc_tip-row.tc_hub)*(r-rh-(0 if row.rotor else float(b['cold_mm'])))/(rt-rh-float(b['cold_mm']))
        lines.append(f'#Profile {k}')
        lines += [f'{x:.6f} {y:.6f} {z:.6f}' for x, y, z in section(b, min(row.r_hub_in,row.r_hub_out)*1e3+fr*(max(row.r_tip_in,row.r_tip_out)-min(row.r_hub_in,row.r_hub_out))*1e3, xc, tc)]
    (d / 'profile.curve').write_text('\n'.join(lines) + '\n')
    g = gaps.get(row.name, 0.0)
    md.append(dict(row=row.name, blades=row.count, rotation='rotating' if row.rotor else 'stationary', rpm=3000 if row.rotor else 0,
                   units='mm', axis='Z', gap_location='shroud (tip)' if row.rotor else 'hub',
                   hot_gap_mm=round(g, 4), gap_for_cfd_mm=round(g, 4),
                   z_in_mm=round(zin, 3), z_out_mm=round(zout, 3)))
with open(OUT / 'machine_data.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(md[0])); w.writeheader(); w.writerows(md)

# Rotor 37 (MERIDL, inches -> mm), axis Z
from rotor37_geometry import parse
g = parse()
d = OUT / 'Rotor37'; d.mkdir(parents=True, exist_ok=True)
wcurve(d / 'hub.curve', [(r * 1e3, 0.0, z * 1e3) for z, r in zip(*g['hub'])])
wcurve(d / 'shroud.curve', [(r * 1e3, 0.0, z * 1e3) for z, r in zip(*g['tip'])])
lines = []
for k in range(g['R'].shape[0]):
    Z, R, T1, T2 = g['Z'][k], g['R'][k], g['T1'][k], g['T2'][k]
    lines.append(f'#Profile {k+1}')
    loop = [(R[i] * cos(T1[i]), R[i] * sin(T1[i]), Z[i]) for i in range(len(Z))] + \
           [(R[i] * cos(T2[i]), R[i] * sin(T2[i]), Z[i]) for i in range(len(Z) - 2, 0, -1)]
    lines += [f'{x*1e3:.6f} {y*1e3:.6f} {z*1e3:.6f}' for x, y, z in loop]
(d / 'profile.curve').write_text('\n'.join(lines) + '\n')
print('TurboGrid curves written for', len(md), 'rows + Rotor 37 ->', OUT)
