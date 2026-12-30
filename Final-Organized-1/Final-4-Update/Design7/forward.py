exec(open('matched.py').read().split("with open('results/matched.csv'")[0])
from cycle import hot_section
base=json.load(open('../Final-4/results/calibration.json'))
trial=cal
out=[]
for label,cfg in [('prior_constants',base),('refit',trial)]:
 cal=cfg;S=M.Settings(dev_offset=cfg['dev_offset'])
 for name in ('iso','tehran_hot'):
  d=derived(SITES[name]);gas=air(d['x_vapour']);T=d['T_K'];p=d['p_Pa'];rr=rows()
  m,pr,eta,df,gmin,it,res,err=evaluate(name,0,0,0)
  gap={x['row']:float(x['hot_mm'])/1e3 for x in read('results/clearance_materials_'+name+'.csv')}
  # Converge the same coupled solution using a nested turbine match on each gap iterate.
  def match(m):
   try:c=M.run_compressor(gas,rr,m,T,p,3000,S,gap)
   except M.Choke:return 1
   def cycle(f):return hot_section(gas,m,c['Tt_out'],c['pt_out'],f,.2,cal['eta_t'],p,cal['eta_gm'],c['work'])
   f=brentq(lambda f:cycle(f)['T4']-cal['T4_base_K'],2,.04*m,xtol=1e-8)
   hs=cycle(f);state.update(c=c,f=f,hs=hs)
   return hs['capacity']/cal['turbine_capacity']-1
  state={}
  for i in range(30):
   m=brentq(match,.8*744*p/101325,1.1*744*p/101325,xtol=1e-8)
   assert abs(match(m))<1e-5
   c=state['c'];hs=state['hs'];new,_=hot_clearances(rr,c['rows'],mat)
   if max(abs(new[k]-gap[k]) for k in gap)<1e-8:break
   gap={k:.3*v+.7*new[k] for k,v in gap.items()}
  else:raise ValueError('gap')
  for key,x,y in [('PR',c['PR'],25),('MW',hs['P_MW'],448),('heat_kJ_kWh',hs['HR'],8182),('exhaust_kg_s',hs['m_g'],765),('exhaust_C',hs['T5_C'],663),('efficiency_pct',360000/hs['HR'],44)]:
   out.append(dict(site=name,case=label,metric=key,OEM_ISO=y,value=x,difference=x-y,percentage=100*(x/y-1) if key!='exhaust_C' else '',air_kg_s=m,fuel_kg_s=state['f'],iterations=i+1))
  save('forward',out)
