import numpy as np, csv, math
from scipy.spatial import cKDTree
from pathlib import Path as P
def read(p):return list(csv.DictReader(open(p)))
def save(n,a):
 if a:
  with open('Results5/'+n+'.csv','w',newline='') as f:
   w=csv.DictWriter(f,a[0]);w.writeheader();w.writerows(a)
allres=[];shock=[];lines=[]
for row in ['R1','R2']:
 geom=next(r for r in read('Design7/results/geometry.csv') if r['row']==row)
 pitch=2*math.pi/int(geom['count'])
 secs=np.loadtxt('Design7/cfd/geometry/'+row+'_sections.txt')
 for site in ['iso','tehran_hot']:
  d=P('Run'+row)/site
  if not (d/'summary.csv').exists():continue
  a=read(d/'summary.csv')[0];a['flow_error_pct']=100*(float(a['flow'])/float(a['ML_flow'])-1);a['angle_error_deg']=float(a['angle'])-float(a['ML_angle'])
  allres.append(a)
  if not (d/'field.csv').exists():continue
  raw=np.loadtxt(d/'field.csv',delimiter=',',skiprows=6)
  X,Y,Z,p,M=raw[:,:5].T
  R=np.hypot(Y,Z);A=np.arctan2(Z,Y)
  tree=cKDTree(np.vstack([np.c_[X,R,1.08*(A+j*pitch)] for j in [-1,0,1]]))
  for sec in (6,9,10):
   xx,yy,zz=secs[secs[:,0]==sec,2:].T/1000
   mid=lambda v:(v[:49]+v[49:][::-1])/2
   x=mid(xx);r=mid(np.hypot(yy,zz));t=mid(np.arctan2(zz,yy))
   assert min(np.diff(x))>0
   cx=np.linspace(-.15,1.05,121);xp=x[0]+cx*(x[-1]-x[0])
   for fr in (.25,.5,.75):
    dist,ix=tree.query(np.c_[xp,np.interp(xp,x,r),1.08*(np.interp(xp,x,t)+fr*pitch)],k=10)
    w=1/(dist**2+1e-8);w/=w.sum(axis=1)[:,None];ix%=len(X)
    m=(w*M[ix]).sum(axis=1);q=(w*p[ix]).sum(axis=1)
    for i in range(len(cx)):lines.append(dict(row=row,site=site,span=(sec-1)/10,pitch=fr,x_c=cx[i],p_Pa=q[i],Mrel=m[i],nearest_mm=dist[i,0]*1000))
    mask=(m[:-8]>1.02)&(m[8:]<.98)&(q[8:]/q[:-8]>1.05)
    j=np.argmax(mask*(q[8:]-q[:-8])*(m[:-8]-m[8:]))
    b=dict(row=row,site=site,span=(sec-1)/10,pitch=fr,max_Mrel=max(m),x_c='',M1='',M2='',pressure_ratio='',nearest_mm='')
    if mask.any():b.update(x_c=round(cx[j+4],3),M1=m[j],M2=m[j+8],pressure_ratio=q[j+8]/q[j],nearest_mm=dist[j+4,0]*1000)
    shock.append(b)
save('comparison',allres);save('shock',shock);save('profiles',lines)
