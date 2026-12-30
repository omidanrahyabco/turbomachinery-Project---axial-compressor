import sys,csv,math,re
from pathlib import Path as P
import numpy as np
sys.path.insert(0,'../Design7/validation')
import rotor37_meanline as r
def read(n):return list(csv.DictReader(open(n)))
def save(n,a):
 with open(n,'w',newline='') as f:
  w=csv.DictWriter(f,a[0]);w.writeheader();w.writerows(a)
exp=sorted(r.experiment(),key=lambda x:x['mdot'])
out=[];res=[];sh=[]
for name,bc,field in [('inlet_002','mass','flow20'),('r125_006','125','r125_006_field'),('p138_001','138','p138_001_field'),('p146_001','146','p146_001_field')]:
 if not P(name+'.csv').exists():continue
 s=P(name+'.out').read_text(errors='ignore')
 a=read(name+'.csv')[0];m=float(a['corrected_flow']);pr=float(a['PR']);eta=float(a['eta'])
 assert 'All target criteria reached' in s
 for block in s.split('OUTER LOOP ITERATION =')[1:]:
  q=dict(run=name,iteration=int(block.split()[0]))
  for var in ['U-Mom','V-Mom','W-Mom','P-Mass','H-Energy','K-TurbKE','O-TurbFreq']:
   hit=re.search(r'\| '+var+r' +\| +[0-9.]+ +\| +([0-9.E+-]+)',block)
   q[var]=float(hit[1]) if hit else ''
  res.append(q)
 def ref(k):
  return np.interp(m,[x['mdot'] for x in exp],[x[k] for x in exp]) if exp[0]['mdot']<=m<=exp[-1]['mdot'] else None
 try:
  pm,_,em,d=r.run(m,r.make_row());alpha=math.degrees(math.atan2(d['ct2'],d['cx2']))
 except r.M.Choke:pm=em=alpha=None
 out.append(dict(run=name,outlet_kPa=bc,iterations=q['iteration'],flow_corr=m,imbalance_pct=a['mass_imbalance_pct'],PR=pr,PR_meanline=pm,PR_map=ref('PR'),err_PR_pct=100*(pr/ref('PR')-1) if ref('PR') else '',eta=eta,eta_meanline=em,eta_map=ref('eta'),err_eta_points=100*(eta-ref('eta')) if ref('eta') else '',angle_cfd_deg=abs(float(a['alpha_out_deg_approx'])),angle_meanline_deg=abs(alpha) if alpha!=None else '',angle_diff=abs(float(a['alpha_out_deg_approx']))-abs(alpha) if alpha!=None else ''))
 if not P(field+'_profiles.csv').exists():continue
 profiles=read(field+'_profiles.csv')
 for i in [5,10,18]:
  for f in [.25,.5,.75]:
   z=[x for x in profiles if int(x['section'])==i and float(x['fraction_pitch'])==f]
   M=np.array([float(x['mach_relative']) for x in z]);pp=np.array([float(x['pressure_Pa']) for x in z]);j=np.argmax((pp[8:]-pp[:-8])*np.maximum(0,M[:-8]-M[8:]))
   sh.append(dict(run=name,section=i,pitch=f,x_c=z[j+4]['z_over_chord'],z_mm=z[j+4]['z_mm'],M1=M[j],M2=M[j+8],p_ratio=pp[j+8]/pp[j],transonic=bool(M[j]>1>M[j+8] and pp[j]<pp[j+8]),nearest_mm=z[j+4]['nearest_mm']))
save('comparison.csv',out);save('residuals.csv',res);save('shock_candidates.csv',sh)

