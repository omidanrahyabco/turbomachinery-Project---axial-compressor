from pathlib import Path
import csv,math,statistics as st,json
def read(n):return list(csv.DictReader(open(n,encoding='utf-8-sig')))
def save(n,a):
 with open('results/'+n+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,a[0]);w.writeheader();w.writerows(a)
out=[];stages=[]
for x in read('results/performance_summary.csv'):
 k=x['point'];r=read('results/rows_'+k+'.csv');p=float(r[0]['pt1']);T=float(r[0]['Tt1']);m=float(x['air_kg_s']);pp=float(r[-1]['pt2']);tt=float(r[-1]['Tt2']);W=1000*float(x['W_comp_MW']);eta=float(x['eta_is']);head=W/m
 for y in r:
  y={key:float(val) if key!='row' else val for key,val in y.items()}
  stages.append(dict(site=k,row=y['row'],p1=y['pt1'],p2=y['pt2'],T1=y['Tt1'],T2=y['Tt2'],row_PR=y['pt2']/y['pt1'],PR_to_here=y['pt2']/p,DeltaT=y['Tt2']-y['Tt1'],angle_absolute_out_deg=math.degrees(math.atan2(y['ct2'],y['cx2'])),DF=y['DF']))
 out.append(dict(site=k,n=3000,T01=T,P01=p,T02=tt,P02=pp,m=m,n_corr=3000/math.sqrt(T/288.15),m_corr=m*math.sqrt(T/288.15)/(p/101325),PR=pp/p,work_kJkg=head,h_is_kJkg=eta*head,eta_is=eta,eta_p=x['eta_p'],W_kW=W,mass_err_kg_s=m+float(x['fuel_kg_s'])-float(x['exhaust_kg_s']),pr_err=pp/p-float(x['PR'])))
save('virtual_test',out);save('stage_trace',stages)
a=read('validation/rotor37_meanline_vs_test.csv')
for key in ['PR_err_pct','eta_err_pts']:
 vals=[float(t[key]) for t in a];print(key,len(vals),st.mean(map(abs,vals)),st.mean(vals))
if Path('results/matched.csv').exists():
 a=read('results/matched.csv');assert len(a)==30
 bands=[]
 for k in ('iso','tehran_hot'):
  rows=[x for x in a if x['site']==k and x['status']=='ok']
  for q in ['PR','eta_is','DF06_margin_pct','min_hot_mm']:
   vals=[float(x[q]) for x in rows if x[q]]
   bands.append(dict(site=k,metric=q,valid=len(vals),base=vals[0],low=min(vals),high=max(vals),half_range=(max(vals)-min(vals))/2))
 save('scenario_ranges',bands)
