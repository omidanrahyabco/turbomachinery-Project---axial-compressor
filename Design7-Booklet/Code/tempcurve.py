from pathlib import Path
import sys,csv,json
sys.path.insert(0,str(Path('work/checklib').resolve()))
file=Path("work/review/Final-Organized-1/Final-4-Update/Design7/meanline/run.py").resolve()
src=file.read_text(encoding="utf8")
__file__=str(file)
exec(src.split('# ------------------------------------------------------------------ ISO')[0])
q=json.loads((RES/'calibration.json').read_text())
SPAN,DEV,eta_t,eta_gm,T4_BASE,K=[q[k] for k in ['span_scale','dev_offset','eta_t','eta_gm','T4_base_K','turbine_capacity']]
m_air=744.646934246826
gaps={x['row']:float(x['hot_mm'])/1000 for x in csv.DictReader(open(RES/'clearance_materials_iso.csv'))}
history=[];points={};TOL_GAP=1e-7
with open('outputs/TehranSweep.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('T_C RH p_Pa air fuel PR eta_is eta_p exit_C MW_comp MW_net HR exhaust_C min_gap_mm maxDF minDH residual gap_error_mm'.split())
 for t in [18.3,-5,0,5,10,15,20,25,30,35,38.888889,40]:
  SITES['scan']=dict(SITES['tehran_annual'],T=t+273.15)
  try:
   exec("for site in ['scan']:"+src.split("for site in ['tehran_annual', 'tehran_hot', 'tehran_cold']:")[1].split('# ------------------------------------------------------------------ outputs')[0])
   c=comp_t
   w.writerow([t,.4,d['p_Pa'],state['ma'],state['mf'],c['PR'],c['eta_is'],c['eta_p'],c['Tt_out']-273.15,h['W_comp_MW'],h['P_MW'],h['HR'],h['T5_C'],1000*min(gaps_t.values()),max(x['DF'] for x in c['rows']),min(x['DH'] for x in c['rows']),state['residual'],history[-1]['max_gap_change_mm']]);f.flush()
  except Exception as ex:print(t,repr(ex),flush=True)
