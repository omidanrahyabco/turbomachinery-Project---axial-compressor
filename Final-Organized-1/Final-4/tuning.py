from pathlib import Path as P
import csv,numpy as np
def load(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(p,rows):
 if rows:
  with open(p,'w',newline='') as f:
   w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
def freq(p):
 x=load(p)[-1];return np.array([float(x['f%d_Hz'%i]) for i in range(1,9)])
def old(k):return freq('reference/modal/'+k+'_campbell.csv')
w=np.array([[.11,.045],[.12,.045]])
pq=np.linalg.solve(np.log(w/.1),np.log(np.array([old('R1_t110_045'),old('R1_t120_045')])/old('R1')))
rows=load('inputs/blade_thickness.csv');cnt={x['row']:int(x['count']) for x in rows};names=['IGV']+list(cnt);cnt['IGV']=40
var={x['name']:[float(x['tc_hub']),float(x['tc_tip'])] for n in ['variants','variants2'] for x in load('reference/'+n+'.csv')}
var.update(dict(R1_t110_045=[.11,.045],R1_t120_045=[.12,.045]))
out=[];fix=[];nd=[];flags=[]
for i,x in enumerate(rows,1):
 k=x['row'];n=cnt[k];orig=x['model'];pt=np.array([float(x['tc_hub']),float(x['tc_tip'])])
 p=P('Mechanical/results/'+k+'_campbell.csv')
 if not p.exists() or not (p.parent/(k+'_static.csv')).exists():continue
 f=freq(p);rot=k[0]=='R'
 def orders():
  if rot:
   for j in range(1,9):yield 'EO'+str(j),j
  for l in names[i-1:i]+names[i+1:i+2]:
   for h in (1,2):yield l+'x'+str(h),cnt[l]*h
 labels=list(orders());ex=np.array([o*50 for l,o in labels]);lim=np.full((8,len(labels)),.05)
 if rot:lim[:3,:4]=.10
 def scores(F):return abs(F[...,None]/ex-1)-lim
 score=scores(f);m,j=np.unravel_index(score.argmin(),score.shape)
 for jj,(l,o) in enumerate(labels):
  r=o%n;mi=score[:,jj].argmin()
  nd.append(dict(row=k,source=l,order=o,ND=min(r,n-r),closest_mode=mi+1,frequency=f[mi],exc_Hz=50*o,margin_pct=100*abs(f[mi]/(50*o)-1),threshold=100*lim[mi,jj]))
 for mm,jj in zip(*np.where(score<0)):
  flags.append(dict(row=k,mode=mm+1,Hz=f[mm],source=labels[jj][0],exc_Hz=ex[jj],distance_pct=100*abs(f[mm]/ex[jj]-1),limit_pct=lim[mm,jj]*100))
 st=load(p.parent/(k+'_static.csv'))[0]
 y=next(z for z in load('Mechanical/inputs/blade_properties.csv') if z['row']==k)
 sf=float(y['yield_MPa'])*float(st['root_area_mm2'])/float(st['root_reaction']) if rot else ''
 out.append(dict(row=k,previous_f1=old(orig)[0],new_f1=f[0],new_f2=f[1],new_f3=f[2],nominal_SF=sf,critical=labels[j][0],mode=m+1,margin_pct=100*abs(f[m]/ex[j]-1),limit_pct=100*lim[m,j],flags=int((score<0).sum())))
 if score.min()>=.005:continue
 variants=[v for v in var if v.split('_')[0]==k]
 if len(variants)>=2:
  A=np.log(np.array([var[v] for v in variants])/.1);B=np.log(np.array([old(v) for v in variants])/old(k))
  sens=np.linalg.solve(A.T@A+.007*np.eye(2),A.T@B+.007*pq)
 else:sens=pq
 choices=np.array([(h/1000,t/1000) for h in range(80,136) for t in range(45,116) if abs(h/1000-pt[0])<=.018 and abs(t/1000-pt[1])<=.022])
 pred=f*np.exp(np.log(choices/pt)@sens)
 slack=scores(pred).min(axis=(1,2))
 rank=np.linalg.norm(choices-pt,axis=1)+4*np.maximum(0,.012-slack)
 j=rank.argmin()
 fix.append(dict(row=k,hub=choices[j,0],tip=choices[j,1],predicted_min_excess_pts=100*slack[j],status='candidate only - requires new solve'))
for key,v in [('modal_screen',out),('modal_flags',flags),('nodal_diameters',nd),('tuning_candidates',fix)]:
 save('results/'+key+'.csv',v)
print(out);print(fix)
