"""Step 5a - meanline validation on NASA Rotor 37 (geometry: MERIDL file; data: 100 % speed map).
The same correlations and code as the M701JAC model (Final-3/meanline/model.py), no tuning."""
import sys, csv
from pathlib import Path
import numpy as np, openpyxl
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'meanline'))
import model as M
from gas import air
from rotor37_geometry import parse, section

g = parse()
mid = section(g, 10)
zh, rh = g['hub']; zt, rt = g['tip']
zle = g['Z'][:, 0]; zte = g['Z'][:, -1]
rhub_in, rtip_in = np.interp(zle[0], zh, rh), np.interp(zle[-1], zt, rt)
rhub_out, rtip_out = np.interp(zte[0], zh, rh), np.interp(zte[-1], zt, rt)
RM = 0.25 * (rhub_in + rtip_in + rhub_out + rtip_out)
M.RM = RM
RPM = 17188.7                                    # 1800 rad/s, standard-day equivalent
TIP = 0.400e-3                                   # running clearance at 100 % speed: 0.325 mm probe + 0.075 mm runout (NASA TM-106711)

SECT = [section(g, j) for j in range(g['R'].shape[0])]
def k1_span(r):
    rr = [x['r'] for x in SECT]; kk = [x['kappa1'] for x in SECT]
    return -float(np.interp(r, rr, kk))

def make_row(ksh=0.7, bl=(0.02, 0.04)):
    return M.Row('R37', True, -mid['kappa1'], -mid['kappa2'], -mid['stagger'], g['nblades'], mid['chord'],
                 mid['chord'] * np.cos(np.radians(mid['stagger'])), mid['tc'], rhub_in, rtip_in, rhub_out, rtip_out,
                 TIP, bl[0], bl[1], ksh, False, k1_span)

def run(mdot, row, S=None):
    gas = air(0.0)                                # dry air, standard day 288.15 K / 101325 Pa
    S = S or M.Settings()
    omega = RPM * np.pi / 30
    ht2, pt2, ct2, d = M.run_row(gas, row, {'dh_stage': 0}, mdot, gas.h(288.15), 101325.0, 0.0, omega, S)
    Tt2 = gas.T_h(ht2); PR = pt2 / 101325.0
    s1 = gas.s(288.15, 101325.0)
    Tis = gas.T_s0(s1 + gas.R * np.log(pt2 / 101325.0))
    eta = (gas.h(Tis) - gas.h(288.15)) / (ht2 - gas.h(288.15))
    return PR, Tt2 / 288.15, eta, d

def experiment():
    wb = openpyxl.load_workbook(HERE / 'rotor37_exp_data.xlsx', data_only=True)
    out = []
    for r in wb['map data'].iter_rows(values_only=True):
        if isinstance(r[1], (int, float)):
            out.append(dict(mdot=r[1] * 0.45359237, PR=r[2], TR=r[3], eta=r[4], note=r[5] or ''))
    return out

if __name__ == '__main__':
    exp = experiment()
    row = make_row()
    print(f"Rotor 37 mean section: r={RM:.4f} m  k1={mid['kappa1']:.2f} k2={mid['kappa2']:.2f} chord={mid['chord']*1e3:.1f} mm "
          f"sigma={row.solidity:.3f} t/c={mid['tc']:.3f}  annulus in {rhub_in:.4f}-{rtip_in:.4f} out {rhub_out:.4f}-{rtip_out:.4f}")
    res = []
    for e in exp:
        try:
            PR, TR, eta, d = run(e['mdot'], row)
            res.append(dict(mdot_kg_s=e['mdot'], PR_exp=e['PR'], PR_model=PR, PR_err_pct=100 * (PR / e['PR'] - 1),
                            TR_exp=e['TR'], TR_model=TR, eta_exp=e['eta'], eta_model=eta, eta_err_pts=100 * (eta - e['eta']),
                            M1rel_mean=d['M1'], M1rel_tip=d['Mtip'], incidence=d['inc'], i_ref=d['istar'],
                            w_profile=d['w_prof'], w_secondary=d['w_sec'], w_shock=d['w_shock'], note=e['note']))
        except M.Choke as c:
            res.append(dict(mdot_kg_s=e['mdot'], PR_exp=e['PR'], PR_model='choke', note=e['note']))
    with open(HERE / 'rotor37_meanline_vs_test.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(res[0])); w.writeheader(); w.writerows(res)
    for r in res:
        if r['PR_model'] == 'choke':
            print(f"{r['mdot_kg_s']:.3f} choke  ({r['note']})"); continue
        print(f"{r['mdot_kg_s']:.3f}  PR {r['PR_exp']:.3f}/{r['PR_model']:.3f} ({r['PR_err_pct']:+.1f}%)  "
              f"eta {r['eta_exp']:.3f}/{r['eta_model']:.3f} ({r['eta_err_pts']:+.1f} pt)  M1tip {r['M1rel_tip']:.2f} "
              f"i-i* {r['incidence']-r['i_ref']:+.1f}  wsh {r['w_shock']:.3f} {r['note']}")
