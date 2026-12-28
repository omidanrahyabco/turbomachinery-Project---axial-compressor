from pathlib import Path
import csv,math,sys,json,itertools
sys.path[:0]=['meanline','inputs']
from site_conditions import SITES,derived
import model as M
from gas import air
from thermomech import Materials
from scipy.optimize import brentq
def read(p):return list(csv.DictReader(open(p)))
def save(p,rows):
 with open('results/'+p+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
cal=json.load(open('results/calibration.json'));S=M.Settings(dev_offset=cal['dev_offset'])
def rows():return M.load_rows(span_scale=cal['span_scale'])
mat=Materials();discs=[];sens=[];catalog=[];checks=[]
for pt in read('results/performance_summary.csv'):
 name=pt['point'];d=derived(SITES[name]);gas=air(d['x_vapour']);m0=float(pt['air_kg_s']);T0=d['T_K']
 G=read('results/clearance_materials_'+name+'.csv')
 g0={x['row']:float(x['hot_mm'])/1000 for x in G}
 for q in G:
  if q['row'][0]!='R':continue
  r=next(r for r in rows() if r.name==q['row']);R=(r.r_hub_in+r.r_hub_out)/2
  mid=q['disc_material'];T=float(q['T_disc_C']);v=lambda k:mat.prop(mid,k,T)
  E=v('E_GPa')*1000;alpha=v('CTE_mean_20C_to_T_1e-6_per_K')*1e-6
  sy=v('yield_MPa');su=v('UTS_MPa');se=v('fatigue_limit_RT_1e7_MPa')*su/mat.prop(mid,'UTS_MPa',20)
  cf=(3+v('poisson'))/8*v('density_kg_m3')*(100*math.pi*R)**2/1e6
  for dt,kt in itertools.product([0,30,60],[1,1.5]):
   th=E*alpha*dt/4;peak=kt*(cf+th);a=peak/2;eq=a/(1-a/su) if a<su else math.inf
   s1=.9*su
   life='outside' if peak>=sy or eq>s1 else '>=1e7 (proxy)' if eq<=se else round(1e3*(eq/s1)**(4/math.log10(se/s1)))
   discs.append(dict(site=name,row=r.name,material=mid,radius_m=R,rim_C=T,deltaT_K=dt,Kt=kt,spin_MPa=cf,thermal_MPa=th,peak_MPa=peak,Sy_MPa=sy,UTS_MPa=su,yield_ratio=sy/peak,UTS_ratio=su/peak,Se_proxy_MPa=se,Goodman_MPa=eq,cycles_proxy=life))
 z=lambda k:float(pt[k])
 for metric,base,val,kind in [('Output_kW',448000,1000*z('P_MW'),'fit'),('HR_kJ_kWh',8182,z('HR_kJ_kWh'),'fit'),('HR_Btu_kWh',7755,z('HR_kJ_kWh')/1.05505585262,'conversion'),('LHV_eff_pct',44,360000/z('HR_kJ_kWh'),'derived'),('PR',25,z('PR'),'fit'),('rpm',3000,3000,'input'),('Exhaust_kg_s',765,z('exhaust_kg_s'),'fit'),('Exhaust_C',663,z('T_exhaust_C'),'fit')]:
  catalog.append(dict(site=name,metric=metric,OEM_ISO=base,model=val,delta=val-base,abs_diff=abs(val-base),pct_vs_ISO=100*(val/base-1) if metric!='Exhaust_C' else '',role=kind if name=='iso' else 'site shift vs ISO'))
 if name not in ['iso','tehran_hot']:continue
 for h,g,t in [(0,0,0),(-2,0,0),(2,0,0),(0,-.1,0),(0,.1,0),(0,0,-3),(0,0,3)]+list(itertools.product([-2,2],[-.1,.1],[-3,3])):
  rr=rows()
  for r in rr[1:]:r.tc*=1+h/100
  gaps={k:v+g/1000 for k,v in g0.items()};m=m0*math.sqrt(T0/(T0+t))
  def run(x):return M.run_compressor(gas,rr,x,T0+t,d['p_Pa'],3000,S,gaps)
  def df(c):return max(x['DF'] for x in c['rows'][1:])
  a=dict(site=name,tc_pct=h,gap_mm=g,dT_K=t,flow=m,status='ok',PR='',eta_is='',DF='',flow_margin_DF06_pct='')
  try:
   c=run(m);a.update(PR=c['PR'],eta_is=c['eta_is'],DF=df(c))
   if df(c)<.6:
    edge=brentq(lambda x:df(run(x))-.6,m*.98,m,xtol=1e-5)
    a.update(flow_margin_DF06_pct=100*(1-edge/m))
   else:a.update(status='DF limit exceeded')
  except (M.Choke,ValueError,OverflowError,ZeroDivisionError) as e:a['status']='edge unknown' if a['PR'] else str(e)
  sens.append(a)
 save('sensitivity',sens);print(name,flush=True)
save('disc_screen',discs);save('catalogue',catalog)
