exec(open('study.py').read().split('for pt in read')[0])
from cycle import hot_section
from thermomech import hot_clearances
def evaluate(name,h,g,t):
 d=derived(SITES[name]);gas=air(d['x_vapour']);T=d['T_K']+t;p=d['p_Pa'];rr=rows()
 for r in rr[1:]:
  r.tc*=1+h/100;r.tc_hub*=1+h/100;r.tc_tip*=1+h/100;r.clearance_cold+=g*.001
 gaps={x['row']:(float(x['hot_mm'])+g)*.001 for x in read('results/clearance_materials_'+name+'.csv')}
 K=cal['turbine_capacity'];m0=744.646934246826*p/101325
 def run(m):return M.run_compressor(gas,rr,m,T,p,3000,S,gaps)
 def match(m):
  try:c=run(m)
  except M.Choke:return 1
  def cycle(f):return hot_section(gas,m,c['Tt_out'],c['pt_out'],f,.2,cal['eta_t'],p,cal['eta_gm'],c['work'])
  f=brentq(lambda f:cycle(f)['T4']-cal['T4_base_K'],2,.04*m,xtol=1e-7)
  return cycle(f)['capacity']/K-1
 for it in range(30):
  m=brentq(match,.8*m0,1.1*m0,xtol=1e-7)
  res=match(m)
  if abs(res)>1e-5:raise ValueError('capacity residual')
  c=run(m);new,_=hot_clearances(rr,c['rows'],mat)
  err=max(abs(new[k]-v) for k,v in gaps.items())
  if err<1e-7:break
  gaps={k:.3*v+.7*new[k] for k,v in gaps.items()}
 else:raise ValueError('gap convergence')
 def peak(m):return max(r['DF'] for r in run(m)['rows'][1:])
 edge=brentq(lambda q:peak(q)-.6,.98*m,m,xtol=1e-6) if peak(m)<.6 else None
 return [m,c['PR'],c['eta_is'],100*(1-edge/m) if edge else '',min(new.values())*1000,it+1,res,err*1000]
with open('results/matched.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('site tc_pct cold_mm dT_K status air PR eta_is DF06_margin_pct min_hot_mm iterations capacity_error gap_error_mm'.split())
 for name in ('iso','tehran_hot'):
  for h,g,t in [(0,0,0),(-2,0,0),(2,0,0),(0,-.1,0),(0,.1,0),(0,0,-3),(0,0,3)]+list(itertools.product([-2,2],[-.1,.1],[-3,3])):
   try:a=['ok']+evaluate(name,h,g,t)
   except Exception as e:a=[str(e)]
   w.writerow([name,h,g,t]+a);f.flush()
