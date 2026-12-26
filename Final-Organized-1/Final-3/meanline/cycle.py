"""Simple-cycle gas-turbine model around the meanline compressor.

Natural gas = CH4 (LHV from the same Cantera data), complete combustion, combustor efficiency 0.999,
combustor pressure loss 4 %, exhaust total pressure 1.02 p_ambient (same assumptions as the earlier
project model). Turbine cooling air (fraction fc of compressor delivery) is mixed with the combustor
exit gas ahead of an effective polytropic expansion; the turbine flow capacity m*sqrt(T)/p at that
mixed state is held constant off-design (choked first vane).
"""
from functools import lru_cache
from math import sqrt, log
import cantera as ct
from scipy.optimize import brentq
from gas import Gas, burn_methane, _SOL

DP_COMB = 0.04
EXH = 1.02
ETA_B = 0.999
_SOL.TPX = 298.15, 101325, 'CH4:1'
_h_ch4_298 = _SOL.enthalpy_mass


def lhv_ch4():
    sol = ct.Solution('gri30.yaml')
    def h(sp, T=298.15):
        sol.TPX = T, 101325, f'{sp}:1'
        return sol.enthalpy_mole
    q = h('CH4') + 2 * h('O2') - h('CO2') - 2 * h('H2O')
    return q / 16.04246          # J/kg (Cantera enthalpies are J/kmol; /kg-per-kmol)


LHV = lhv_ch4()


def h_fuel(T=288.15):
    _SOL.TPX = T, 101325, 'CH4:1'
    return _SOL.enthalpy_mass


@lru_cache(maxsize=512)
def _gas_from_Y(key):
    Y = dict(key)
    _SOL.TPY = 300, 101325, Y
    X = {s: x for s, x in zip(_SOL.species_names, _SOL.X) if x > 1e-9}
    return Gas(X)


def mixed_gas(Y):
    key = tuple(sorted((k, round(v, 5)) for k, v in Y.items() if v > 1e-7))
    return _gas_from_Y(key)


def mass_fractions(X):
    _SOL.TPX = 300, 101325, X
    return {s: y for s, y in zip(_SOL.species_names, _SOL.Y) if y > 1e-12}


def hot_section(air_gas, m_air, T3, p3, m_fuel, fc, eta_t, p_amb, eta_gm, w_c):
    """Combustor + cooling-air mixing + effective turbine. Returns dict."""
    m_c = m_air * (1 - fc)
    far = m_fuel / m_c
    prod = mixed_gas(mass_fractions(burn_methane(air_gas.X, far)))
    h_in = (m_c * air_gas.h(T3) + m_fuel * h_fuel() - (1 - ETA_B) * m_fuel * LHV) / (m_c + m_fuel)
    T4 = prod.T_h(h_in)
    # mix with cooling air
    Yp = mass_fractions(prod.X); Ya = mass_fractions(air_gas.X)
    m4 = m_c + m_fuel
    m_g = m4 + fc * m_air
    Ym = {k: (m4 * Yp.get(k, 0) + fc * m_air * Ya.get(k, 0)) / m_g for k in set(Yp) | set(Ya)}
    mix = mixed_gas(Ym)
    h4m = (m4 * prod.h(T4) + fc * m_air * air_gas.h(T3)) / m_g
    T4m = mix.T_h(h4m)
    p4 = p3 * (1 - DP_COMB)
    p5 = EXH * p_amb
    T5 = mix.T_s0(mix.s0(T4m) + eta_t * mix.R * log(p5 / p4))
    w_t = m_g * (h4m - mix.h(T5))
    shaft = w_t - m_air * w_c
    P = eta_gm * shaft
    return dict(T4_C=T4 - 273.15, T4mix_C=T4m - 273.15, p4=p4, T5_C=T5 - 273.15, m_g=m_g, P_MW=P / 1e6,
                W_turb_MW=w_t / 1e6, W_comp_MW=m_air * w_c / 1e6, shaft_MW=shaft / 1e6,
                HR=3600 * m_fuel * LHV / P if P > 0 else float('nan'),
                capacity=m_g * sqrt(T4m) / p4, far=far, T4=T4)
