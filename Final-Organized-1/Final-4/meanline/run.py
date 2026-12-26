"""Final 4 - steps 4 and 7 (first pass) + Tehran prediction + coupled material/clearance loop.

Level A  (pure prediction): G633 geometry unscaled Final-4, loss model as published, cold clearances.
Level B  (ISO calibration): two compressor knobs and two cycle knobs, iterated together with the
         per-row hot-clearance loop until every catalogue figure is reproduced:
           compressor  span_scale  -> exit axial velocity = design 196.44 m/s (annulus blockage allowance)
                       dev_offset  -> PR = 25.00 at the catalogue air flow
           cycle       eta_t       -> exhaust temperature 663 C
                       eta_gm      -> output 448 MW   (fuel from heat rate 8182, air from exhaust 765 kg/s)
Tehran   : calibrated machine at 3000 rpm, base load = ISO combustor-exit temperature, turbine flow
           capacity fixed; per-row clearance loop re-converged at every site.
Run: python run.py        (about 10-20 min on 2 cores)   Outputs -> Final-4/results/
"""
import csv, json, sys, time
from math import pi, atan2, degrees, sqrt
from pathlib import Path
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'inputs'))
import model as M
from gas import air
from cycle import hot_section, LHV
from thermomech import Materials, hot_clearances
from site_conditions import SITES, derived

RES = HERE.parent / 'results'; RES.mkdir(exist_ok=True)
CAT = dict(P=448.0, HR=8182.0, m_exh=765.0, T_exh=663.0, PR=25.0)
CX_DESIGN = 196.43754024
FC = 0.20                       # cooling-air fraction (assumption; sensitivity reported)

TOL_GAP = 1e-6                  # 0.001 mm convergence of every row gap
mat = Materials()
log = []


def note(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); log.append(s)


def compressor(gasA, m_air, Tt, pt, span_scale, dev, gaps, rpm=3000.0):
    rows = M.load_rows(span_scale=span_scale)
    S = M.Settings(dev_offset=dev)
    cl = gaps
    return rows, M.run_compressor(gasA, rows, m_air, Tt, pt, rpm, S, cl)


def gap_loop(fun, gaps0, label, history):
    """fun(gaps) -> (rows, comp); iterates hot gaps to a fixed point."""
    gaps = dict(gaps0) if gaps0 else None
    for it in range(1, 40):
        rows, comp = fun(gaps)
        new, rec = hot_clearances(rows, comp['rows'], mat)
        dmax = max(abs(new[k] - (gaps or {}).get(k, rows[i + 1].clearance_cold)) for i, k in enumerate(new))
        history.append(dict(point=label, iteration=it, max_gap_change_mm=dmax * 1e3, PR=comp['PR'],
                            eta_p=comp['eta_p'], min_hot_gap_mm=min(new.values()) * 1e3,
                            mean_hot_gap_mm=sum(new.values()) / len(new) * 1e3))
        gaps = {k: (gaps[k] + 0.7 * (v - gaps[k])) if gaps else v for k, v in new.items()}
        if dmax < TOL_GAP:
            return rows, comp, new, rec
    raise RuntimeError('gap loop did not converge')


# ------------------------------------------------------------------ ISO
iso = derived(SITES['iso'])
gA = air(iso['x_vapour'])
m_fuel = CAT['HR'] * CAT['P'] * 1e3 / 3600 / (LHV / 1e3)      # kg/s
m_air = CAT['m_exh'] - m_fuel
note(f'LHV CH4 = {LHV/1e6:.3f} MJ/kg, fuel = {m_fuel:.4f} kg/s, air = {m_air:.4f} kg/s')

# Level A: unscaled Final-4
levelA = {}
for m in [m_air, 0.99 * m_air, 0.98 * m_air, 0.97 * m_air, 0.96 * m_air]:
    try:
        _, c = compressor(gA, m, iso['T_K'], iso['p_Pa'], 1.0, 0.0, None)
        levelA[m] = dict(PR=c['PR'], eta_p=c['eta_p'])
    except M.Choke as e:
        levelA[m] = dict(choke=str(e))
note('Level A (unscaled Final-4, correlations unmodified):', {round(k, 1): v for k, v in levelA.items()})

# Level B: calibration with nested loops
history = []
calib_hist = []


def solve_dev(span, gaps, target=CAT['PR']):
    def f(dv):
        try:
            _, c = compressor(gA, m_air, iso['T_K'], iso['p_Pa'], span, dv, gaps)
            return c['PR'] - target
        except M.Choke:
            return -target
    return brentq(f, -4.0, 3.0, xtol=1e-8)


def solve_span(gaps):
    def g(sp):
        dv = solve_dev(sp, gaps)
        _, c = compressor(gA, m_air, iso['T_K'], iso['p_Pa'], sp, dv, gaps)
        calib_hist.append(dict(span_scale=sp, dev_offset=dv, PR=c['PR'], cx_exit=c['rows'][-1]['cx2'], eta_p=c['eta_p']))
        return c['rows'][-1]['cx2'] - CX_DESIGN
    sp = brentq(g, 1.015, 1.067, xtol=1e-8)
    return sp, solve_dev(sp, gaps)


gaps={b['row']:float(b['cold_mm'])*.001-float(x['max_closure_mm'])*.001 for b,x in zip(M._read(M.GEOM),M._read(HERE.parent/'reference/required_cold_clearance.csv')) if b['row']==x['row']}
assert len(gaps)==30
knobs=(1.03164,-.622)
for outer in range(1, 30):
    knobs = solve_span(gaps)
    rows, comp, new, rec = gap_loop(lambda gg: compressor(gA, m_air, iso['T_K'], iso['p_Pa'], knobs[0], knobs[1], gg),
                                    gaps, f'ISO-calibration-{outer}', history)
    change = max(abs(new[k] - (gaps or {}).get(k, 0)) for k in new) if gaps else 1.0
    gaps = new
    note(f'ISO outer {outer}: span_scale={knobs[0]:.6f} dev_offset={knobs[1]:.5f} PR={comp["PR"]:.5f} '
         f'eta_p={comp["eta_p"]:.5f} max gap change={change*1e3:.5f} mm')
    if change < TOL_GAP and abs(comp['PR'] - 25) < 1e-4 and abs(comp['rows'][-1]['cx2'] - CX_DESIGN) < 1e-3:
        break
else: raise RuntimeError("calibration residual")
SPAN, DEV = knobs
w_c = comp['work']
T3, p3 = comp['Tt_out'], comp['pt_out']


def cyc(eta_t, eta_gm, fc=FC, mf=m_fuel, ma=m_air, T3_=None, p3_=None, wc=None, pamb=iso['p_Pa'], gas=gA):
    return hot_section(gas, ma, T3_ or T3, p3_ or p3, mf, fc, eta_t, pamb, eta_gm, wc if wc is not None else w_c)


eta_t = brentq(lambda e: cyc(e, 1.0)['T5_C'] - CAT['T_exh'], 0.70, 0.99, xtol=1e-9)
r = cyc(eta_t, 1.0)
eta_gm = CAT['P'] / r['shaft_MW']
iso_out = cyc(eta_t, eta_gm)
note(f'cycle calibration: eta_t={eta_t:.5f} eta_gm={eta_gm:.5f} T4={iso_out["T4_C"]:.1f} C '
     f'T4mix={iso_out["T4mix_C"]:.1f} C -> P={iso_out["P_MW"]:.4f} MW HR={iso_out["HR"]:.3f} '
     f'Texh={iso_out["T5_C"]:.4f} C exh={iso_out["m_g"]:.4f} kg/s')
sens = []
for fc in [0.15, 0.20, 0.25]:
    et = brentq(lambda e: cyc(e, 1.0, fc)['T5_C'] - CAT['T_exh'], 0.6, 0.995, xtol=1e-9)
    rr = cyc(et, 1.0, fc)
    sens.append(dict(cooling_fraction=fc, eta_t=et, eta_gm=CAT['P'] / rr['shaft_MW'], T4_C=rr['T4_C'], T4mix_C=rr['T4mix_C']))
note('cooling-fraction sensitivity:', sens)
T4_BASE = iso_out['T4']
K = iso_out['capacity']

points = {'iso': dict(site='iso', m_air=m_air, m_fuel=m_fuel, comp=comp, cycle=iso_out, rec=rec, gaps=gaps, rows=rows)}

# ------------------------------------------------------------------ Tehran
for site in ['tehran_annual', 'tehran_hot', 'tehran_cold']:
    d = derived(SITES[site])
    g = air(d['x_vapour'])
    t0 = time.time()
    state = {}

    def match(ma, gg):
        rows_, c = compressor(g, ma, d['T_K'], d['p_Pa'], SPAN, DEV, gg)
        wc = c['work']
        mf = brentq(lambda f: hot_section(g, ma, c['Tt_out'], c['pt_out'], f, FC, eta_t, d['p_Pa'], eta_gm, wc)['T4'] - T4_BASE,
                    2.0, 0.05 * ma * (1 - FC), xtol=1e-7)
        h = hot_section(g, ma, c['Tt_out'], c['pt_out'], mf, FC, eta_t, d['p_Pa'], eta_gm, wc)
        state.update(rows=rows_, comp=c, mf=mf, hs=h, ma=ma)
        return h['capacity'] - K

    def solve_point(gg):
        """Operating point: turbine flow capacity = ISO value. Choked compressor rows (flow above the
        3000 rpm characteristic) count as positive residual (PR too low to back the turbine)."""
        def F(ma):
            try:
                return match(ma, gg)
            except M.Choke:
                return 1.0
        lo, hi = 0.80 * m_air * d['delta'], 1.10 * m_air * d['delta']
        if not (F(lo) < 0 < F(hi)):
            raise RuntimeError(f'{site}: bracket failed')
        ma = brentq(F, lo, hi, xtol=1e-7, maxiter=200)
        res = F(ma)
        if abs(res) > 1e-6 * K * 100:
            # landed on the choke edge: take the largest unchoked flow just below
            for k in range(60):
                ma -= 1e-6 * 2 ** k
                try:
                    res = match(ma, gg); break
                except M.Choke:
                    pass
        state['residual'] = res / K
        return state['rows'], state['comp']

    rows_t, comp_t, gaps_t, rec_t = gap_loop(solve_point, gaps, site, history)
    assert abs(state['residual'])<1e-5
    points[site] = dict(site=site, m_air=state['ma'], m_fuel=state['mf'], comp=comp_t, cycle=state['hs'],
                        rec=rec_t, gaps=gaps_t, rows=rows_t)
    h = state['hs']
    note(f'{site}: capacity residual={state["residual"]:.2e} air={state["ma"]:.3f} kg/s PR={comp_t["PR"]:.4f} eta_p={comp_t["eta_p"]:.4f} P={h["P_MW"]:.3f} MW '
         f'HR={h["HR"]:.2f} Texh={h["T5_C"]:.2f} C exh={h["m_g"]:.2f} kg/s T3={comp_t["Tt_out"]-273.15:.1f} C '
         f'({time.time()-t0:.0f} s)')

# ------------------------------------------------------------------ outputs
def write(name, rows_):
    with open(RES / name, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(rows_[0])); w.writeheader(); w.writerows(rows_)


write('loop_history_clearance.csv', history)
write('loop_history_calibration.csv', calib_hist)
write('cooling_fraction_sensitivity.csv', sens)
summary = []
for k, p in points.items():
    c, h = p['comp'], p['cycle']
    summary.append(dict(point=k, air_kg_s=p['m_air'], fuel_kg_s=p['m_fuel'], PR=c['PR'], eta_p=c['eta_p'],
                        eta_is=c['eta_is'], T_discharge_C=c['Tt_out'] - 273.15, P_MW=h['P_MW'], HR_kJ_kWh=h['HR'],
                        T_exhaust_C=h['T5_C'], exhaust_kg_s=h['m_g'], T4_C=h['T4_C'], T4mix_C=h['T4mix_C'],
                        W_comp_MW=h['W_comp_MW'], min_hot_gap_mm=min(p['gaps'].values()) * 1e3))
write('performance_summary.csv', summary)
for k, p in points.items():
    write(f'rows_{k}.csv', [{kk: (round(vv, 6) if isinstance(vv, float) else vv) for kk, vv in dd.items()}
                           for dd in p['comp']['rows']])
    write(f'clearance_materials_{k}.csv', p['rec'])
json.dump(dict(span_scale=SPAN, dev_offset=DEV, eta_t=eta_t, eta_gm=eta_gm, cooling_fraction=FC, T4_base_K=T4_BASE,
               turbine_capacity=K, LHV_J_kg=LHV, catalogue=CAT, levelA={str(round(k, 2)): v for k, v in levelA.items()},
               log=log), open(RES / 'calibration.json', 'w'), indent=1, default=float)
import pickle
pickle.dump({k: dict(m_air=p['m_air'], comp=p['comp'], gaps=p['gaps'], cycle=p['cycle']) for k, p in points.items()},
            open(RES / 'points.pkl', 'wb'))
note('done')
