"""Steady-state hot running clearance of every rotor tip and cantilevered-stator hub gap.

Per row, from the converged aerodynamic state:
  rotor blade metal T  = static T + r_f (relative total T - static T)        (recovery r_f = 0.9)
  stator blade metal T = static T + r_f (absolute total T - static T)
  drum / disc rim T    = mean absolute total T of the row (cavity air ~ gas path, no cooling flow)
  casing wall T        = static T + r_f (absolute total T - static T)
Displacements (cold build at 20 C):
  thermal   u = alpha_mean(T) (T - 20) L                       (alpha: mean CTE from materials.csv)
  disc rim  u = rho w^2 r^3 (1 - nu) / (4 E)                   (solid uniform disc of rim radius r)
  blade     d = rho w^2 / (2E) [ r_t^2 (r_t - r_h) - (r_t^3 - r_h^3)/3 ]   (untapered blade stretch)
  rotor tip gap      = c_cold + u_casing - (u_disc,th + u_disc,cf + u_blade,th + d_blade,cf)
  stator hub gap     = c_cold + u_casing - u_stator_blade,th - (u_disc,th + u_disc,cf)
Transient pinch (start-up, shut-down) is NOT covered here: that is roadmap step 29.
"""
import csv
from math import pi
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
INP = Path(__file__).resolve().parents[1] / 'inputs'
R_F = 0.9
T_COLD = 20.0


class Materials:
    def __init__(self):
        self.tab = {}
        with open(INP / 'materials.csv', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                self.tab.setdefault(r['material_id'], []).append(r)
        self.assign = {}
        with open(INP / 'row_materials.csv', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                self.assign[r['component']] = r['material_id']

    def prop(self, mid, key, T_C):
        rows = self.tab[mid]
        T = np.array([float(r['T_C']) for r in rows])
        v = np.array([float(r[key]) for r in rows])
        return float(np.interp(T_C, T, v))       # clamped beyond the table (flagged elsewhere)

    def const(self, mid, key):
        return float(self.tab[mid][0][key])

    def tmax(self, mid):
        return self.const(mid, 'max_service_C')


def growth(mat, mid, T_C, L):
    return mat.prop(mid, 'CTE_mean_20C_to_T_1e-6_per_K', T_C) * 1e-6 * (T_C - T_COLD) * L


def disc_cf(mat, mid, T_C, r, omega):
    rho, nu = mat.const(mid, 'density_kg_m3'), mat.const(mid, 'poisson')
    E = mat.prop(mid, 'E_GPa', T_C) * 1e9
    return rho * omega ** 2 * r ** 3 * (1 - nu) / (4 * E)


def blade_cf(mat, mid, T_C, rh, rt, omega):
    rho = mat.const(mid, 'density_kg_m3')
    E = mat.prop(mid, 'E_GPa', T_C) * 1e9
    return rho * omega ** 2 / (2 * E) * (rt * rt * (rt - rh) - (rt ** 3 - rh ** 3) / 3)


def tapered_cf(mat,mid,T,rh,rt,omega,h,t):
    # integral of centrifugal tensile force divided by local EA, A proportional to t/c.
    u=(np.arange(128)+0.5)/128
    L=rt-rh
    a=h+(t-h)*u
    F=rh*h*(1-u)+(rh*(t-h)+L*h)*(1-u**2)/2+L*(t-h)*(1-u**3)/3
    return float(np.mean(F/a))*L**2*mat.const(mid,'density_kg_m3')*omega**2/(mat.prop(mid,'E_GPa',T)*1e9)

def hot_clearances(rows, diags, mat, rpm=3000.0, casing='WC9'):
    """Returns {row: clearance_m} and a list of per-row records."""
    omega = rpm * pi / 30
    out, rec = {}, []
    stage = 0
    for row, d in zip(rows, diags):
        if row.name == 'IGV':
            continue
        n = int(row.name[1:])
        disc = mat.assign[f'Disc{n}']
        blade = mat.assign[row.name]
        Ts = 0.5 * (d['T1'] + d['T2']) - 273.15
        Tt = 0.5 * (d['Tt1'] + d['Tt2']) - 273.15
        Ttr = d['Ttr1'] - 273.15
        T_cas = Ts + R_F * (Tt - Ts)
        T_disc = Tt
        rh = 0.5 * (row.r_hub_in + row.r_hub_out)
        rt = 0.5 * (row.r_tip_in + row.r_tip_out)
        u_cas = growth(mat, casing, T_cas, rt)
        u_disc = growth(mat, disc, T_disc, rh) + disc_cf(mat, disc, T_disc, rh, omega)
        if row.rotor:
            T_blade = Ts + R_F * (Ttr - Ts)
            u_bl_th = growth(mat, blade, T_blade, rt - rh - row.clearance_cold)
            u_bl_cf = tapered_cf(mat, blade, T_blade, rh, rt-row.clearance_cold, omega,row.tc_hub,row.tc_tip)
            gap = row.clearance_cold + u_cas - (u_disc + u_bl_th + u_bl_cf)
        else:
            T_blade = T_cas
            u_bl_th = growth(mat, blade, T_blade, rt - rh - row.clearance_cold)
            u_bl_cf = 0.0
            gap = row.clearance_cold + u_cas - u_bl_th - u_disc
        out[row.name] = gap
        rec.append(dict(row=row.name, blade_material=blade, disc_material=disc, casing_material=casing,
                        T_blade_C=T_blade, T_disc_C=T_disc, T_casing_C=T_cas,
                        blade_tmax_C=mat.tmax(blade), disc_tmax_C=mat.tmax(disc), casing_tmax_C=mat.tmax(casing),
                        E_blade_GPa=mat.prop(blade, 'E_GPa', T_blade),
                        yield_blade_MPa=mat.prop(blade, 'yield_MPa', T_blade),
                        cold_mm=row.clearance_cold * 1e3, casing_growth_mm=u_cas * 1e3,
                        disc_growth_mm=u_disc * 1e3, blade_thermal_mm=u_bl_th * 1e3,
                        blade_centrifugal_mm=u_bl_cf * 1e3, hot_mm=gap * 1e3, span_mm=row.span * 1e3))
    return out, rec


def blade_root_stress(mat, mid, T_C, rh, rt, rpm=3000.0, taper=1.0):
    """Centrifugal root stress of an untapered blade (MPa); taper<1 for tapered airfoils."""
    omega = rpm * pi / 30
    return taper * mat.const(mid, 'density_kg_m3') * omega ** 2 * (rt * rt - rh * rh) / 2 / 1e6
