import sys,csv,math,itertools,json
from pathlib import Path as P
import numpy as np
sys.path[:0]=['Design7/inputs','Design7/meanline']
from gas import air
from site_conditions import derived,SITES
def read(s):return list(csv.DictReader(open('Design7/results/'+s+'.csv')))
def save(n,rows):
 with open('Results5/'+n+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
tt=[];unc=[];stations=[]
for x in read('virtual_test'):
 site=x['site'];gas=air(derived(SITES[site])['x_vapour'])
 r=read('rows_'+site);assert len(r)==31
 v=np.array([float(r[0]['pt1']),float(r[-1]['pt2']),float(r[0]['Tt1']),float(r[-1]['Tt2']),float(x['m'])])
 def calc(v):
  p,q,T,U,m=v;pr=q/p;h=gas.h(U)-gas.h(T);Ts=gas.T_s0(gas.s0(T)+gas.R*math.log(pr))
  return np.array([pr,(gas.h(Ts)-gas.h(T))/h,gas.R*math.log(pr)/(gas.s0(U)-gas.s0(T)),m*h/1e6,m*math.sqrt(T/288.15)*101325/p,Ts])
 y=calc(v);sd=np.array([v[0]*.001,v[1]*.001,.2,.2,v[4]*.003])
 J=np.array([(calc(v+e)-calc(v-e))/2 for e in np.diag(sd)])
 for i,k in enumerate(['PR','eta_is','eta_p','MW','mcorr','T2s']):
  u=np.linalg.norm(J[:,i]);unc.append(dict(site=site,quantity=k,nominal=y[i],u=u,U_k2=2*u,**dict(zip(['P1','P2','T1','T2','flow'],J[:,i]))))
 for row in r:
  stations.append(dict(site=site,row=row['row'],Pt1=row['pt1'],Pt2=row['pt2'],Tt1=row['Tt1'],Tt2=row['Tt2'],row_work_MW=v[4]*(gas.h(float(row['Tt2']))-gas.h(float(row['Tt1'])))/1e6))
 W=sum(t['row_work_MW'] for t in stations if t['site']==site)
 assert abs(W-y[3])<1e-4 and abs(y[1]-float(x['eta_is']))<1e-5
 tt.append(dict(site=site,PR=y[0],eta_is=y[1],eta_p=y[2],MW=y[3],sum_rows_MW=W,diff_MW=W-y[3],delta_PR=y[0]-float(x['PR']),delta_eta=y[1]-float(x['eta_is'])))
save('test',tt);save('measurement_uncertainty',unc);save('work_trace',stations)
sens=[]
for name in ['iso','tehran_hot']:
 a=[x for x in read('matched') if x['site']==name]
 assert len(a)==15 and all(t['status']=='ok' for t in a)
 for k in ['PR','eta_is','DF06_margin_pct','min_hot_mm']:
  b=np.array([float(t[k]) for t in a]);du=(b[2:7:2]-b[1:6:2])/2/math.sqrt(3);u=np.linalg.norm(du)
  sens.append(dict(site=name,metric=k,nominal=b[0],u_local=u,u2_local=2*u,**dict(zip(['thickness_pct_variance','gap_pct_variance','temp_pct_variance'],100*du**2/u**2)),min_scenario=b.min(),max_scenario=b.max()))
save('input_uncertainty',sens)
