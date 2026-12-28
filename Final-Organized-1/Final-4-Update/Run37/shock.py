from pathlib import Path
import numpy as np,csv,sys
sys.path.insert(0,'../Design7/validation')
from rotor37_geometry import parse
from scipy.spatial import cKDTree
g=parse();a=sys.argv[1];raw=np.loadtxt(a+'.csv',delimiter=',',skiprows=6);x,y,z,p,m,u,v,w=raw.T
r=np.hypot(x,y);t=np.arctan2(y,x);pitch=np.pi/18
tree=cKDTree(np.vstack([np.c_[z,r,.215*(t+j*pitch)] for j in [-1,0,1]]))
with open(a+'_profiles.csv','w',newline='') as f:
 wr=csv.writer(f);wr.writerow('section fraction_pitch z_mm z_over_chord mach_relative pressure_Pa nearest_mm'.split())
 for i in [5,10,18]:
  Z=g['Z'][i];R=g['R'][i];A=(g['T1'][i]+g['T2'][i])/2
  for frac in [.25,.5,.75]:
   zz=np.linspace(Z[0]-.008,Z[-1]+.003,161);cc=(zz-Z[0])/(Z[-1]-Z[0]);tt=np.interp(zz,Z,A)+pitch*frac
   d,ids=tree.query(np.c_[zz,np.interp(zz,Z,R),.215*tt],k=12);ids%=len(z)
   wt=1/(d**2+1e-8);wt/=wt.sum(axis=1)[:,None];M=(wt*m[ids]).sum(axis=1);P=(wt*p[ids]).sum(axis=1)
   for vals in zip(zz*1000,cc,M,P,d[:,0]*1000):wr.writerow([i,frac,*vals])
   j=np.argmax((P[8:]-P[:-8])*np.maximum(0,M[:-8]-M[8:]))
   print(i,frac,*[round(x,3) for x in [cc[j+4],M[j],M[j+8],P[j+8]/P[j],d[j+4,0]*1000]])
