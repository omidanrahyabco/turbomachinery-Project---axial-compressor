"""Real-gas (thermally perfect) properties for humid air and natural-gas combustion products.

Thermodynamic data: Cantera gri30.yaml (NASA-7 polynomials). Each composition is tabulated once
on a 0.5 K grid (200-2300 K) and then interpolated, which keeps the meanline fast while using the
same data as the earlier project scripts (which also took their NASA-7 coefficients from Cantera).
Transport: Sutherland viscosity for air (adequate for Reynolds-number corrections).
"""
from functools import lru_cache
import numpy as np
import cantera as ct

P_REF = 101325.0
T_GRID = np.arange(200.0, 2300.0001, 0.5)
_SOL = ct.Solution('gri30.yaml')
DRY_AIR = {'N2': 0.78084, 'O2': 0.20946, 'AR': 0.00934, 'CO2': 0.00036}


def humid_air(x_h2o):
    """Mole fractions of humid air with water-vapour mole fraction x_h2o."""
    X = {k: v * (1 - x_h2o) for k, v in DRY_AIR.items()}
    X['H2O'] = X.get('H2O', 0.0) + x_h2o
    return X


def burn_methane(X_air, fuel_air_mass):
    """Complete combustion of CH4 in humid air (lean). Returns product mole fractions."""
    _SOL.TPX = 300, P_REF, X_air
    mw_air = _SOL.mean_molecular_weight
    n_fuel = fuel_air_mass * mw_air / 16.04246      # mol CH4 per mol air
    n = {k: v for k, v in X_air.items()}
    n['O2'] -= 2 * n_fuel
    if n['O2'] <= 0:
        raise ValueError('rich mixture')
    n['CO2'] = n.get('CO2', 0) + n_fuel
    n['H2O'] = n.get('H2O', 0) + 2 * n_fuel
    tot = sum(n.values())
    return {k: v / tot for k, v in n.items()}


class Gas:
    """Thermally perfect gas of fixed composition. h in J/kg (absolute, includes formation), s0 in J/kg/K."""

    def __init__(self, X):
        self.X = dict(X)
        _SOL.TPX = 300.0, P_REF, self.X
        self.R = ct.gas_constant / _SOL.mean_molecular_weight
        arr = ct.SolutionArray(_SOL, len(T_GRID))
        arr.TPX = T_GRID, P_REF, self.X
        self.h_t, self.s0_t, self.cp_t = (np.array(arr.enthalpy_mass), np.array(arr.entropy_mass),
                                          np.array(arr.cp_mass))

    def h(self, T):   return np.interp(T, T_GRID, self.h_t)
    def s0(self, T):  return np.interp(T, T_GRID, self.s0_t)
    def cp(self, T):  return np.interp(T, T_GRID, self.cp_t)
    def T_h(self, h): return np.interp(h, self.h_t, T_GRID)
    def T_s0(self, s0): return np.interp(s0, self.s0_t, T_GRID)

    def s(self, T, p):
        return self.s0(T) - self.R * np.log(p / P_REF)

    def p_from(self, T, s):
        """Pressure at temperature T on the isentrope of entropy s."""
        return P_REF * np.exp((self.s0(T) - s) / self.R)

    def gamma(self, T):
        c = self.cp(T)
        return c / (c - self.R)

    def a(self, T):
        return np.sqrt(self.gamma(T) * self.R * T)

    @staticmethod
    def mu(T):
        return 1.716e-5 * (T / 273.15) ** 1.5 * (273.15 + 110.4) / (T + 110.4)

    def static(self, ht, s, V):
        """Static T, p, rho from stagnation enthalpy, entropy and speed."""
        T = self.T_h(ht - 0.5 * V * V)
        p = self.p_from(T, s)
        return T, p, p / (self.R * T)


@lru_cache(maxsize=64)
def air_gas(x_h2o_rounded):
    return Gas(humid_air(x_h2o_rounded))


def air(x_h2o):
    return air_gas(round(float(x_h2o), 6))
