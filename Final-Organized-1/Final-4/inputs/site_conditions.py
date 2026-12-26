"""Ambient operating points for the M701JAC redesign: ISO reference + three Tehran points.

Run:  python site_conditions.py      -> writes site_conditions.csv next to this file
Use:  from site_conditions import SITES, derived
      d = derived(SITES['tehran_hot'])

The compressor geometry is designed at ISO (so it stays comparable with the OEM catalogue).
The Tehran points are OFF-DESIGN cases: at a fixed mechanical speed of 3000 rpm the corrected
speed changes with inlet temperature, so their blade-row conditions must come from the
performance map (stage-stacking step), not from the design-point velocity triangles.

Sources
  [NOAA]  NOAA/NCEI Engineering Weather Data, Tehran WMO 407540, 1967-1996:
          https://www.ncei.noaa.gov/pub/data/EngineeringWeatherData_CDROM/engwx/tehran_ir.pdf
          0.4% cooling dry bulb 102 F, MCWB 63 F, humidity ratio 39 gr/lb
          99.6% heating dry bulb 23 F, MCWB 21 F, humidity ratio 14 gr/lb
          average pressure 25.97 inHg, elevation 3908 ft
  [JMA]   JMA climate normals, Tehran/Mehrabad 40754 (monthly means; annual mean 18.3 C is the
          average of the 12 monthly values): https://www.data.jma.go.jp/cpd/monitor/nrmlist/NrmMonth.php?stn=40754
  [ISO]   ISO 2314 reference: 15 C, 101.325 kPa, 60 % RH. Vapour pressure kept as 0.60*1705 Pa
          so the existing ISO boundary conditions are reproduced exactly.
"""
from math import exp, log, sqrt
from pathlib import Path
import csv

GR_PER_LB = 7000.0          # grains per pound -> kg/kg = gr/lb / 7000
INHG = 3386.389             # Pa per inHg
T_REF, P_REF = 288.15, 101325.0
EPS = 18.01528 / 28.9647    # Mw/Ma


def psat(t_k):
    """Saturation vapour pressure over water/ice, Pa (Sonntag 1990 / ITS-90)."""
    if t_k >= 273.15:
        return exp(-6096.9385 / t_k + 21.2409642 - 2.711193e-2 * t_k
                   + 1.673952e-5 * t_k ** 2 + 2.433502 * log(t_k))
    return exp(-6024.5282 / t_k + 29.32707 + 1.0613868e-2 * t_k
               - 1.3198825e-5 * t_k ** 2 - 0.49382577 * log(t_k))


def F(t_f):
    return (t_f - 32.0) * 5.0 / 9.0 + 273.15


P_TEHRAN = 25.97 * INHG     # [NOAA] average station pressure, ~87.94 kPa

# Each site gives T [K], p [Pa] and exactly one humidity spec: pv_Pa, w (kg/kg dry air) or RH.
SITES = {
    'iso': dict(T=T_REF, p=P_REF, pv_Pa=0.60 * 1705.0,
                role='design point; catalogue comparison',
                source='ISO 2314 reference conditions'),
    'tehran_annual': dict(T=273.15 + 18.3, p=P_TEHRAN, RH=0.40,
                          role='site rating point (annual mean)',
                          source='T: [JMA] mean of monthly normals; p: [NOAA]; RH 40 % is an ASSUMPTION (no verified annual-mean source found)'),
    'tehran_hot': dict(T=F(102), p=P_TEHRAN, w=39 / GR_PER_LB,
                       role='hot day: lowest corrected speed, max metal temperature, min output',
                       source='[NOAA] 0.4 % cooling design dry bulb with coincident humidity ratio'),
    'tehran_cold': dict(T=F(23), p=P_TEHRAN, w=14 / GR_PER_LB,
                        role='cold day: highest corrected speed, IGV closure, surge-margin check, icing check',
                        source='[NOAA] 99.6 % heating design dry bulb with coincident humidity ratio'),
}


def vapour_pressure(site):
    if 'pv_Pa' in site:
        return site['pv_Pa']
    if 'w' in site:
        return site['p'] * site['w'] / (EPS + site['w'])
    return site['RH'] * psat(site['T'])


def wet_bulb(t_k, p, w):
    """Psychrometric wet-bulb temperature by bisection (adiabatic saturation, ASHRAE form)."""
    tdb = t_k - 273.15
    lo, hi = tdb - 40.0, tdb
    for _ in range(80):
        twb = (lo + hi) / 2
        ps = psat(twb + 273.15)
        ws = EPS * ps / (p - ps)
        if twb >= 0:
            w_calc = ((2501 - 2.326 * twb) * ws - 1.006 * (tdb - twb)) / (2501 + 1.86 * tdb - 4.186 * twb)
        else:
            w_calc = ((2830 - 0.24 * twb) * ws - 1.006 * (tdb - twb)) / (2830 + 1.86 * tdb - 2.1 * twb)
        if w_calc > w:
            hi = twb
        else:
            lo = twb
    return (lo + hi) / 2 + 273.15


def derived(site):
    T, p = site['T'], site['p']
    pv = vapour_pressure(site)
    x = pv / p                              # water-vapour mole fraction (used by the gas model)
    w = EPS * pv / (p - pv)
    rh = pv / psat(T)
    theta, delta = T / T_REF, p / P_REF
    R_moist = 8314.462618 / ((1 - x) * 28.9647 + x * 18.01528)
    rho = p / (R_moist * T)
    return dict(
        T_K=T, T_C=T - 273.15, p_Pa=p, RH=rh, w_kg_kg=w, x_vapour=x,
        wet_bulb_C=wet_bulb(T, p, w) - 273.15,
        density_kg_m3=rho,
        theta=theta, delta=delta,
        corrected_speed_pct=100 / sqrt(theta),
        # first-order mass-flow ratio at constant corrected flow; the true value needs the map
        mass_flow_ratio_const_corrected_flow=delta / sqrt(theta),
        density_ratio_vs_iso=rho / derived_iso_rho(),
    )


def derived_iso_rho():
    s = SITES['iso']
    x = s['pv_Pa'] / s['p']
    return s['p'] / (8314.462618 / ((1 - x) * 28.9647 + x * 18.01528) * s['T'])


if __name__ == '__main__':
    out = Path(__file__).resolve().parent / 'site_conditions.csv'
    rows = []
    for name, s in SITES.items():
        d = derived(s)
        rows.append(dict(site=name, **{k: round(v, 6) for k, v in d.items()}, role=s['role'], source=s['source']))
    with open(out, 'w', newline='', encoding='utf-8') as fp:
        wr = csv.DictWriter(fp, list(rows[0]))
        wr.writeheader(); wr.writerows(rows)
    for r in rows:
        print(f"{r['site']:14s} T={r['T_C']:6.1f} C  p={r['p_Pa']/1000:7.2f} kPa  RH={100*r['RH']:5.1f} %  "
              f"Twb={r['wet_bulb_C']:5.1f} C  Ncorr={r['corrected_speed_pct']:6.2f} %  "
              f"m/m_iso~{r['mass_flow_ratio_const_corrected_flow']:.3f}")
