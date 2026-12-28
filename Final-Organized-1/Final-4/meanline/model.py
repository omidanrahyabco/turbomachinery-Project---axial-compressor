"""Row-by-row meanline model of the M701JAC redesign (G633 blading) with an empirical loss set.

Correlations (all angles in degrees, measured from axial, positive in the direction that the
row turns the flow away from: rotor uses -beta, stator uses +alpha):
  reference incidence & deviation : Lieblein NACA-65 rules in the curve-fit form of Aungier
                                     (2003, Axial-Flow Compressors, ch. 6)
  off-design deviation slope      : Aungier (2003)
  profile loss                    : Lieblein equivalent diffusion ratio (Deq) -> wake momentum
                                     thickness, with off-reference incidence term
  secondary + annulus loss        : Howell (1945) drag coefficients
  shock loss                      : normal shock at the Miller-Lewis-Hartmann mean passage Mach,
                                     averaged over the supersonic part of the span
  tip / hub clearance loss        : Lakshminarayana (1970) efficiency decrement
Each correlation has a multiplier in Settings so its weight can be studied or calibrated openly.
"""
from dataclasses import dataclass, field
from math import pi, radians, degrees, tan, atan, cos, sqrt, exp, log, atan2
from pathlib import Path
import csv
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
GEOM = PARENT = Path(__file__).resolve().parents[1] / 'inputs' / 'blade_thickness.csv'
RPM = 3000.0
RM = 1.08092795              # constant mean radius of the redesign [m]


# ----------------------------------------------------------------------------- geometry
@dataclass
class Row:
    name: str
    rotor: bool
    k1: float                 # metal inlet angle, signed (deg)
    k2: float                 # metal outlet angle, signed (deg)
    stagger: float
    count: int
    chord: float              # m
    cx: float                 # axial chord, m
    tc: float                 # max thickness / chord
    r_hub_in: float
    r_tip_in: float
    r_hub_out: float
    r_tip_out: float
    clearance_cold: float     # m (rotor tip / cantilevered-stator hub)
    blockage_in: float
    blockage_out: float
    Ksh: float = 1.0          # profile-shape factor (NACA-65 = 1)
    variable: bool = False    # IGV / VSV rows can be re-staggered
    k1_span: object = None    # optional callable r -> signed inlet metal angle (deg); default: G633 CAD twist rule

    @property
    def sign(self):
        return -1.0 if self.rotor else 1.0

    def area(self, inlet=True):
        rh, rt = (self.r_hub_in, self.r_tip_in) if inlet else (self.r_hub_out, self.r_tip_out)
        return pi * (rt * rt - rh * rh)

    @property
    def span(self):
        return 0.5 * ((self.r_tip_in - self.r_hub_in) + (self.r_tip_out - self.r_hub_out))

    @property
    def pitch(self):
        return 2 * pi * RM / self.count

    @property
    def solidity(self):
        return self.chord / self.pitch


def _read(path):
    with open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def load_rows(igv_setting=29.62, blockage=(0.02, 0.08), span_scale=1.0):
    br = _read(GEOM)
    zn = {b['row']:{j:b['base_'+j] for j in ('hub_in','hub_out','tip_in','tip_out')} for b in br}
    z1 = zn['R1']
    rows = [Row('IGV', False, 0.0, igv_setting, igv_setting / 2, 40, 0.20, 0.18, 0.08,
                float(z1['hub_in']) / 1e3, float(z1['tip_in']) / 1e3,
                float(z1['hub_in']) / 1e3, float(z1['tip_in']) / 1e3, 0.0, blockage[0], blockage[0], 1.0, True)]
    n = len(br)
    for i, b in enumerate(br):
        z = zn[b['row']]
        bl_in = blockage[0] + (blockage[1] - blockage[0]) * i / n
        bl_out = blockage[0] + (blockage[1] - blockage[0]) * (i + 1) / n
        rows.append(Row(b['row'], b['row'].startswith('R'), float(b['metal_in_deg']), float(b['metal_out_deg']),
                        float(b['stagger_deg']), int(b['count']), float(b['chord_mm']) / 1e3,
                        float(b['axial_chord_mm']) / 1e3, float(b['tc_mid']),
                        float(z['hub_in']) / 1e3, float(z['tip_in']) / 1e3,
                        float(z['hub_out']) / 1e3, float(z['tip_out']) / 1e3,
                        float(b['cold_mm']) / 1e3, bl_in, bl_out,
                        1.0, b['row'] in ('S1', 'S2', 'S3')))
        rows[-1].tc_hub=float(b['tc_hub'])
        rows[-1].tc_tip=float(b['tc_tip'])
        rows[-1].x_mm=float(b['x_center_mm'])
    if span_scale != 1.0:
        f = span_scale
        for r in rows:
            r.r_hub_in = RM - f * (RM - r.r_hub_in); r.r_tip_in = RM + f * (r.r_tip_in - RM)
            r.r_hub_out = RM - f * (RM - r.r_hub_out); r.r_tip_out = RM + f * (r.r_tip_out - RM)
    return rows


# ----------------------------------------------------------------------------- correlations
@dataclass
class Settings:
    k_profile: float = 1.0
    k_secondary: float = 1.0
    k_shock: float = 1.0
    k_clearance: float = 1.0
    dev_offset: float = 0.0       # uniform deviation offset (calibration knob), deg
    igv_loss: float = 0.03        # IGV loss coefficient on exit dynamic head
    spans: int = 11               # spanwise stations for Mach / shock estimate
    shock_turn_factor: float = 1.0    # weight of local incidence in the suction-surface expansion
    shock_camber_factor: float = 0.0  # weight of front camber (camber/4); 0 = expansion by incidence only


def ref_incidence(b1, sig, tc, camber, ksh=1.0):
    p = 0.914 + sig ** 3 / 160
    i010 = b1 ** p / (5 + 46 * exp(-2.3 * sig)) - 0.1 * sig ** 3 * exp((b1 - 70) / 4)
    q = 0.28 / (0.1 + tc ** 0.3)
    kt = (10 * tc) ** q
    n = 0.025 * sig - 0.06 - (b1 / 90) ** (1 + 1.2 * sig) / (1.5 + 0.43 * sig)
    return ksh * kt * i010 + n * camber


def ref_deviation(b1, sig, tc, camber, ksh=1.0):
    d010 = 0.01 * sig * b1 + (0.74 * sig ** 1.9 + 3 * sig) * (b1 / 90) ** (1.67 + 1.09 * sig)
    kt = 6.25 * tc + 37.5 * tc ** 2
    x = b1 / 100
    m1 = 0.17 - 0.0333 * x + 0.333 * x * x
    bexp = 0.9625 - 0.17 * x - 0.85 * x ** 3
    return ksh * kt * d010 + m1 / sig ** bexp * camber


def dev_slope(b1, sig):
    return (1 + (sig + 0.25 * sig ** 4) * (b1 / 53) ** 2.5) / exp(3.1 * sig)


def prandtl_meyer(M, g):
    if M <= 1:
        return 0.0
    a = sqrt((g + 1) / (g - 1))
    return degrees(a * atan(sqrt((M * M - 1) / a / a)) - atan(sqrt(M * M - 1)))


def inv_prandtl_meyer(nu, g):
    lo, hi = 1.0, 4.0
    for _ in range(60):
        m = (lo + hi) / 2
        if prandtl_meyer(m, g) < nu:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def normal_shock_pt_ratio(M, g):
    if M <= 1:
        return 1.0
    a = ((g + 1) * M * M / ((g - 1) * M * M + 2)) ** (g / (g - 1))
    b = ((g + 1) / (2 * g * M * M - (g - 1))) ** (1 / (g - 1))
    return a * b


# ----------------------------------------------------------------------------- row solver
class Choke(Exception):
    pass


def solve_cx(gas, mdot, A, ht, s, ctheta, cx_guess):
    """Subsonic axial velocity satisfying continuity; raises Choke beyond the mass-flux maximum."""
    def mflux(cx):
        T, p, rho = gas.static(ht, s, sqrt(cx * cx + ctheta * ctheta))
        return rho * cx * A
    # bracket the maximum of rho*cx
    cxs = np.linspace(5.0, 450.0, 90)
    f = np.array([mflux(c) for c in cxs])
    jmax = int(np.argmax(f))
    if f[jmax] < mdot:
        raise Choke(f'mass flux max {f[jmax]:.1f} < {mdot:.1f}')
    lo, hi = 5.0, cxs[jmax]
    for _ in range(60):
        mid = (lo + hi) / 2
        if mflux(mid) < mdot:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, f[jmax]


def run_row(gas, row, st, mdot, ht, pt, ctheta, omega, S, clearance=None, restagger=0.0):
    """One blade row at the mean radius. st: dict with previous cx for guesses.
    Returns exit state and a diagnostics dict."""
    U = omega * RM if row.rotor else 0.0
    s1 = gas.s(gas.T_h(ht), pt)
    A1 = row.area(True) * (1 - row.blockage_in)
    A2 = row.area(False) * (1 - row.blockage_out)
    cx1, mmax1 = solve_cx(gas, mdot, A1, ht, s1, ctheta, st.get('cx', 190.0))
    V1 = sqrt(cx1 * cx1 + ctheta * ctheta)
    T1, p1, rho1 = gas.static(ht, s1, V1)
    a1 = gas.a(T1)
    g1 = gas.gamma(T1)
    wth1 = ctheta - U
    W1 = sqrt(cx1 * cx1 + wth1 * wth1)
    htr = gas.h(T1) + 0.5 * W1 * W1                      # relative stagnation enthalpy (rothalpy+U^2/2)
    Ttr1 = gas.T_h(htr)
    ptr1 = gas.p_from(Ttr1, s1)
    M1 = W1 / a1
    # turning-positive angles
    sg = row.sign
    b1 = degrees(atan2(sg * wth1, cx1))
    k1 = sg * row.k1 + restagger
    k2 = sg * row.k2 + restagger
    camber = k1 - k2
    sig = row.solidity
    inc = b1 - k1
    # reference incidence / deviation (iterate on reference inlet angle)
    bref = k1
    for _ in range(4):
        istar = ref_incidence(max(bref, 1.0), sig, row.tc, camber, row.Ksh)
        bref = k1 + istar
    dstar = ref_deviation(max(bref, 1.0), sig, row.tc, camber, row.Ksh)
    slope = dev_slope(max(bref, 1.0), sig)
    dev = dstar + slope * (inc - istar) + S.dev_offset
    b2 = k2 + dev
    # ------------------------------------------------------------------ losses
    if row.name == 'IGV':
        omega_loss = None
    else:
        tb1, tb2 = tan(radians(b1)), tan(radians(b2))
        # Deq with actual velocity ratio (estimated with cx2 ~ cx1 first, refined below)
        omega_loss = 0.0
    out = None
    cx2 = cx1
    dS_tc = 0.0
    for outer in range(6):
        wth2_sign = tan(radians(b2))             # tangent of turning-positive exit angle
        if row.name == 'IGV':
            ptr2 = ptr1                         # loss applied after exit solve
        else:
            W2_est = cx2 / cos(radians(b2))
            ratio = W1 / W2_est
            dinc = inc - istar
            a_inc = 0.0117 * abs(dinc) ** 1.43 * (1.0 if dinc > 0 else 0.5)
            Deq = ratio * (1.12 + a_inc + 0.61 * cos(radians(b1)) ** 2 / sig * (tb1 - tb2))
            Deq_c = min(max(Deq, 1.0), 2.2)
            theta_c = 0.004 / (1 - 1.17 * log(Deq_c))
            Re = rho1 * W1 * row.chord / gas.mu(T1)
            if Re < 2.5e5:
                theta_c *= (2.5e5 / Re) ** 0.166
            cb1, cb2 = cos(radians(b1)), cos(radians(b2))
            w_prof = S.k_profile * 2 * sig * theta_c / cb2 * (cb1 / cb2) ** 2
            bm = atan((tb1 + tb2) / 2)
            CL = 2 / sig * (tb1 - tb2) * cos(bm)
            fac = sig * cb1 ** 2 / cos(bm) ** 3
            w_sec = S.k_secondary * fac * 0.018 * CL * CL
            w_ann = S.k_secondary * fac * 0.020 * row.pitch / row.span
            # shock: spanwise relative Mach with upstream swirl ~ r^-0.5 (stator design rule)
            w_shock, frac_sup, Mtip = 0.0, 0.0, M1
            rh, rt = row.r_hub_in, row.r_tip_in
            rr = np.linspace(rh, rt, S.spans)
            wts = rr / rr.sum()
            Mloc = []
            for r_, wt in zip(rr, wts):
                ct_r = ctheta * (RM / r_) ** 0.5
                u_r = omega * r_ if row.rotor else 0.0
                wl = sqrt(cx1 * cx1 + (ct_r - u_r) ** 2)
                Ml = wl / a1
                Mloc.append(Ml)
                if Ml > 1.0:
                    bl = degrees(atan2(sg * (ct_r - u_r), cx1))
                    if row.k1_span is not None:
                        kl = sg * row.k1_span(r_) + restagger
                    elif row.rotor:   # G633 CAD rule: tan(k) shifts with blade speed at constant swirl
                        kl = degrees(atan(tan(radians(k1)) + (r_ - RM) * omega / cx1))
                    else:             # G633 CAD rule for stators: tan(k) ~ r^-0.5
                        kl = degrees(atan(tan(radians(k1)) * (r_ / RM) ** -0.5))
                    turn = max(bl - kl, 0.0) * S.shock_turn_factor + camber / 4 * S.shock_camber_factor
                    Mss = inv_prandtl_meyer(prandtl_meyer(Ml, g1) + turn, g1)
                    Ms = 0.5 * (Ml + Mss)
                    pr_ = normal_shock_pt_ratio(Ms, g1)
                    dyn = 1 - (1 + (g1 - 1) / 2 * Ml * Ml) ** (-g1 / (g1 - 1))
                    w_shock += wt * (1 - pr_) / dyn
                    frac_sup += wt
            w_shock *= S.k_shock
            Mtip = Mloc[-1]
            omega_loss = w_prof + w_sec + w_ann + w_shock
            ptr2 = ptr1 - omega_loss * (ptr1 - p1)
        s2 = gas.s(Ttr1, ptr2) + dS_tc
        # exit continuity: cx2 with W2 = cx2/cos(b2)
        def mflux2(c):
            W2 = c / cos(radians(b2))
            T, p, rho = gas.static(htr, s2, W2)
            return rho * c * A2
        cs = np.linspace(5.0, 450.0, 90)
        f = np.array([mflux2(c) for c in cs])
        jm = int(np.argmax(f))
        if f[jm] < mdot:
            raise Choke(f'{row.name} exit choke')
        lo, hi = 5.0, cs[jm]
        for _ in range(50):
            m_ = (lo + hi) / 2
            if mflux2(m_) < mdot:
                lo = m_
            else:
                hi = m_
        cx2_new = (lo + hi) / 2
        W2 = cx2_new / cos(radians(b2))
        T2, p2, rho2 = gas.static(htr, s2, W2)
        wth2 = sg * cx2_new * tan(radians(b2))
        ct2 = wth2 + U
        ht2 = gas.h(T2) + 0.5 * (cx2_new ** 2 + ct2 ** 2)
        if row.name == 'IGV':
            # loss on exit dynamic head, then re-solve once more with that entropy
            dpt = S.igv_loss * (gas.p_from(gas.T_h(ht2), s2) - p2)
            pt_ex = gas.p_from(gas.T_h(ht2), s2) - dpt
            dS_tc = gas.s(gas.T_h(ht2), pt_ex) - gas.s(gas.T_h(ht2), gas.p_from(gas.T_h(ht2), s2)) + (dS_tc if outer else 0)
            if outer == 0:
                cx2 = cx2_new
                continue
        # clearance loss (Lakshminarayana) as entropy rise
        if row.name != 'IGV':
            tau = row.clearance_cold if clearance is None else clearance
            if tau <= 0: raise ValueError(row.name+" nonpositive gap")
            lam = tau / row.span
            dh0 = abs(U * (ct2 - ctheta)) if row.rotor else abs(st.get('dh_stage', 0.0))
            psi = dh0 / (omega * RM) ** 2
            bmr = atan((tan(radians(b1)) + tan(radians(b2))) / 2)
            phi = cx1 / (omega * RM)
            AR = row.span / row.chord
            sc = row.pitch / row.chord
            if psi > 0 and lam > 0:
                deta = 0.7 * lam * psi / cos(bmr) * (1 + 10 * sqrt(phi * lam * AR / (psi * sc * cos(bmr))))
            else:
                deta = 0.0
            deta *= S.k_clearance
            Tt2 = gas.T_h(ht2)
            dS_new = deta * dh0 / Tt2
            if abs(dS_new - dS_tc) < 1e-6 and abs(cx2_new - cx2) < 1e-4:
                cx2 = cx2_new
                dS_tc = dS_new
                break
            dS_tc = dS_new
        cx2 = cx2_new
    Tt2 = gas.T_h(ht2)
    pt2 = gas.p_from(Tt2, s2)
    diag = dict(row=row.name, cx1=cx1, cx2=cx2, ct1=ctheta, ct2=ct2, U=U, W1=W1, W2=W2, M1=M1, M1_abs=V1 / a1,
                Mtip=(Mtip if row.name != 'IGV' else V1 / a1), sup_frac=(frac_sup if row.name != 'IGV' else 0.0),
                beta1=b1, beta2=b2, kappa1=k1, kappa2=k2, inc=inc, istar=istar, dev=dev, dstar=dstar,
                Deq=(Deq if row.name != 'IGV' else 0), DF=(1 - W2 / W1 + abs(wth1 - wth2) / (2 * sig * W1)),
                DH=W2 / W1, omega=(omega_loss or 0), w_prof=(w_prof if row.name != 'IGV' else 0),
                w_sec=(w_sec + w_ann if row.name != 'IGV' else 0), w_shock=(w_shock if row.name != 'IGV' else 0),
                dS_clear=dS_tc if row.name != 'IGV' else 0, T1=T1, p1=p1, T2=T2, p2=p2, Tt1=gas.T_h(ht), Tt2=Tt2,
                pt1=pt, pt2=pt2, Ttr1=Ttr1, ptr1=ptr1, rho1=rho1, Re=rho1 * W1 * row.chord / gas.mu(T1),
                mflux_margin=mmax1 / mdot - 1, sigma=sig)
    st['cx'] = cx2
    return ht2, pt2, ct2, diag


def run_igv(gas, row, st, mdot, ht, pt, S, restagger=0.0):
    """Inlet guide vane: axial inflow, exit flow angle = setting - 2 deg (fixed deviation),
    loss coefficient S.igv_loss on the exit dynamic head."""
    alpha = radians(row.k2 + restagger - 2.0)
    A1 = row.area(True) * (1 - row.blockage_in)
    s = gas.s(gas.T_h(ht), pt)
    cx1, mmax = solve_cx(gas, mdot, A1, ht, s, 0.0, 190.0)
    T1, p1, rho1 = gas.static(ht, s, cx1)
    for _ in range(8):
        def mflux(c):
            T, p, rho = gas.static(ht, s, c / cos(alpha))
            return rho * c * A1
        lo, hi = 5.0, 400.0
        cs = np.linspace(lo, hi, 80); f = np.array([mflux(c) for c in cs]); j = int(np.argmax(f))
        if f[j] < mdot:
            raise Choke('IGV exit choke')
        lo, hi = 5.0, cs[j]
        for _ in range(50):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if mflux(m) < mdot else (lo, m)
        cx2 = (lo + hi) / 2
        V2 = cx2 / cos(alpha)
        T2, p2, rho2 = gas.static(ht, s, V2)
        ptis = gas.p_from(gas.T_h(ht), s)
        pt2 = pt - S.igv_loss * (ptis - p2)
        s_new = gas.s(gas.T_h(ht), pt2)
        if abs(s_new - s) < 1e-7:
            break
        s = s_new
    ct2 = cx2 * tan(alpha)
    st['cx'] = cx2
    a1 = gas.a(T1)
    d = dict(row='IGV', cx1=cx1, cx2=cx2, ct1=0.0, ct2=ct2, U=0.0, W1=cx1, W2=V2, M1=cx1 / a1, M1_abs=cx1 / a1,
             Mtip=V2 / gas.a(T2), sup_frac=0.0, beta1=0.0, beta2=degrees(alpha), kappa1=0.0, kappa2=row.k2 + restagger,
             inc=0.0, istar=0.0, dev=2.0, dstar=2.0, Deq=0.0, DF=0.0, DH=V2 / cx1, omega=S.igv_loss, w_prof=S.igv_loss,
             w_sec=0.0, w_shock=0.0, dS_clear=0.0, T1=T1, p1=p1, T2=T2, p2=p2, Tt1=gas.T_h(ht), Tt2=gas.T_h(ht),
             pt1=pt, pt2=pt2, Ttr1=gas.T_h(ht), ptr1=pt, rho1=rho1, Re=rho1 * cx1 * row.chord / gas.mu(T1),
             mflux_margin=mmax / mdot - 1, sigma=row.solidity)
    return ht, pt2, ct2, d


def run_compressor(gas, rows, mdot, Tt_in, pt_in, rpm=RPM, S=None, clearances=None, vsv=None):
    """March through IGV + 30 rows. vsv: dict row-> restagger (deg, + closes)."""
    S = S or Settings()
    omega = rpm * pi / 30
    ht, pt, ct = gas.h(Tt_in), pt_in, 0.0
    st, diags = {}, []
    for k, row in enumerate(rows):
        if row.rotor:
            st['dh_stage'] = 0.0
        c = None if clearances is None else clearances.get(row.name)
        rs = (vsv or {}).get(row.name, 0.0)
        if row.name == 'IGV':
            ht_new, pt, ct, d = run_igv(gas, row, st, mdot, ht, pt, S, rs)
        else:
            ht_new, pt, ct, d = run_row(gas, row, st, mdot, ht, pt, ct, omega, S, c, rs)
        if row.rotor:
            st['dh_stage'] = ht_new - ht
        ht = ht_new
        diags.append(d)
    Tt_out = gas.T_h(ht)
    PR = pt / pt_in
    s_in = gas.s(Tt_in, pt_in)
    T_is = gas.T_s0(s_in + gas.R * np.log(pt / 101325.0))
    eta_is = (gas.h(T_is) - gas.h(Tt_in)) / (ht - gas.h(Tt_in))
    eta_p = gas.R * log(PR) / (gas.s0(Tt_out) - gas.s0(Tt_in))
    return dict(PR=PR, Tt_out=Tt_out, pt_out=pt, ht_out=ht, eta_is=eta_is, eta_p=eta_p,
                work=ht - gas.h(Tt_in), mdot=mdot, rows=diags)
