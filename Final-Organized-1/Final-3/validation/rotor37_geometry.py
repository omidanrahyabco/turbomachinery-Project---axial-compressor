"""Parse NASA Rotor 37 MERIDL geometry (inches, radians) and derive meanline blade parameters."""
import re, numpy as np
from pathlib import Path
IN = 0.0254
def parse(path=Path(__file__).with_name('rotor37_meridl.txt')):
    lines = path.read_text().splitlines()
    nums = lambda ls: [float(x) for l in ls for x in l.split()]
    i_hub = next(i for i, l in enumerate(lines) if l.startswith('+NHUB'))
    nh, nt = [int(x) for x in lines[i_hub + 1].split()]
    seps = [i for i, l in enumerate(lines) if l.startswith('+--------')]
    hub = nums(lines[seps[0] + 1:seps[1]]); tip = nums(lines[seps[1] + 1:next(i for i, l in enumerate(lines) if l.startswith('****') and i > seps[1])])
    i_b = next(i for i, l in enumerate(lines) if l.startswith('+NBLD'))
    nb, ncut, npt = [int(x) for x in lines[i_b + 1].split()]
    blade = nums(lines[i_b + 3:])
    n = ncut * npt
    Z, R, T1, T2 = [np.array(blade[k * n:(k + 1) * n]).reshape(ncut, npt) for k in range(4)]
    return dict(hub=(np.array(hub[:nh]) * IN, np.array(hub[nh:2 * nh]) * IN),
                tip=(np.array(tip[:nt]) * IN, np.array(tip[nt:2 * nt]) * IN),
                nblades=nb, Z=Z * IN, R=R * IN, T1=T1, T2=T2)

def section(g, j):
    Z, R, T1, T2 = g['Z'][j], g['R'][j], g['T1'][j], g['T2'][j]
    Tc = 0.5 * (T1 + T2)
    rbar = R.mean()
    y = rbar * Tc                                  # tangential coordinate of camber line
    t = R * np.abs(T2 - T1)                        # tangential thickness
    dz, dy = np.gradient(Z), np.gradient(y)
    ang = np.degrees(np.arctan2(dy, dz))
    f = (Z - Z[0]) / (Z[-1] - Z[0])               # axial-chord fraction
    def slope_at(a, b):
        m = (f >= a) & (f <= b)
        return np.degrees(np.arctan(np.polyfit(Z[m], y[m], 1)[0]))
    k1 = slope_at(0.02, 0.08); k2 = slope_at(0.92, 0.98)
    chord = np.hypot(Z[-1] - Z[0], y[-1] - y[0])
    stagger = np.degrees(np.arctan2(y[-1] - y[0], Z[-1] - Z[0]))
    tmax = (t * np.cos(np.radians(ang))).max()
    return dict(r=rbar, z_le=Z[0], z_te=Z[-1], kappa1=k1, kappa2=k2, chord=chord, stagger=stagger,
                tc=tmax / chord, solidity=chord * g['nblades'] / (2 * np.pi * rbar))

if __name__ == '__main__':
    g = parse()
    print('blades', g['nblades'], 'hub r LE..', g['hub'][1].min(), 'tip r', g['tip'][1].max())
    for j in [0, 5, 10, 15, 20]:
        print(j, {k: round(float(v), 4) for k, v in section(g, j).items()})
