import os,sys,csv,time
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path as P
import numpy as np
sys.path.append('work/checklib')
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh,splu
from scipy.interpolate import CubicSpline
D=P('work/review/Final-Organized-1/Final-4-Update/Design7')
def data(n):return list(csv.DictReader(open(D/(n+'.csv'),encoding='utf-8-sig')))
allg=data('results/geometry')
materials=data('inputs/materials')
def grid(N):
 return np.indices(N).reshape(3,-1).T
li=grid((3,3,3))
N=[];G=[];weights=[]
for idx in li:
 x=np.array([-np.sqrt(.6),0,np.sqrt(.6)])[idx];weights.append(np.array([5.,8.,5.])[idx].prod()/729)
 f=np.stack([x*(x-1)*.5,1-x*x,x*(x+1)*.5])[li,np.arange(3)]
 df=np.stack([x-.5,-2*x,x+.5])[li,np.arange(3)]
 N.append(f.prod(1));G.append(np.stack([df[:,i]*f[:,(i+1)%3]*f[:,(i+2)%3] for i in range(3)],axis=1))
N=np.array(N); G=np.array(G)
def solve(j,n,m,l,site):
 st=time.time()
 row=allg[j];name=row['row'];rot=name.startswith('R')
 fl=data('results/rows_'+site)[j+1];cl=data('results/clearance_materials_'+site)[j]
 mdot=float(next(x for x in data('results/performance_summary') if x['point']==site)['air_kg_s'])
 mat=[x for x in materials if x['material_id']==cl['blade_material']]
 T=float(cl['T_blade_C'])
 def prop(k,t=T):return np.interp(t,[float(x['T_C']) for x in mat],[float(x[k]) for x in mat])
 E=prop('E_GPa')*1e9;nu=prop('poisson');rho=prop('density_kg_m3')
 mu=E/2/(1+nu);la=2*mu*nu/(1-2*nu)
 sec=np.loadtxt(D/'cfd/geometry'/(name+'_sections.txt'))[:,2:].reshape(11,98,3)/1000
 # Interpolate each face along the original cosine sampling parameter and span
 sec=CubicSpline(np.arange(11),sec)(np.linspace(0,10,2*m+1))
 sides=np.stack([sec[:,:49],sec[:,49:][:,::-1]])
 s=CubicSpline(np.arange(49),sides,axis=2)(np.linspace(0,48,2*n+1))
 t=np.linspace(0,1,2*l+1)[:,None,None,None]
 xyz=(s[0]*(1-t)+s[1]*t).reshape(-1,3)
 shape=(2*l+1,2*m+1,2*n+1)
 labels=np.arange(len(xyz)).reshape(shape);labels[:,:,0]=labels[0,:,0]
 used,labels=np.unique(labels.ravel(),return_inverse=True);xyz=xyz[used];labels=labels.reshape(shape)
 fix=labels[:,0 if rot else -1,:].ravel()
 elem=labels[tuple((grid((l,m,n))[:,None,:]*2+li).transpose(2,0,1))]
 X=xyz[elem]
 J=X.transpose(0,2,1)[:,None]@G
 det=np.linalg.det(J)
 if np.sign(det).min()!=np.sign(det).max():raise ValueError((name,'fold',det.min(),det.max()))
 dv=abs(det)*weights
 vol=dv.sum()
 B=G@np.linalg.inv(J)
 nd=len(xyz)
 rr=np.repeat(elem,27,axis=1).ravel();cc=np.tile(elem,(1,27)).ravel()
 def A(q):return sp.coo_matrix((q.ravel(),(rr,cc)),shape=(nd,nd)).tocsr()
 M=A(N.T@(dv[:,:,None]*N))*rho
 def cross(i,k):return B[:,:,:,i].transpose(0,2,1)@(dv[:,:,None]*B[:,:,:,k])
 C=[[A(cross(i,k)) for k in range(3)] for i in range(3)]
 L=sum(C[i][i] for i in range(3))*mu
 K=sp.bmat([[la*C[i][k]+mu*C[k][i]+(L if i==k else 0) for k in range(3)] for i in range(3)],format='csc')
 MM=sp.block_diag([M]*3,format='csc')
 free=np.setdiff1d(np.arange(nd*3),np.concatenate([fix+i*nd for i in range(3)]))
 def cut(x):return x[free,:][:,free].tocsc()
 R=xyz.copy();R[:,0]=0;om=100*np.pi if rot else 0
 Fc=(M@R)*om**2
 Ft=mdot*(float(fl['ct1'])-float(fl['ct2']))/int(row['count'])
 Fg=(M@np.ones(nd))*Ft/(rho*vol)
 F=Fc.copy();F[:,2]+=Fg
 lu=splu(cut(K))
 def static(F):
  U=np.zeros(nd*3);U[free]=lu.solve(F.T.ravel()[free]);err=(K@U-F.T.ravel()).reshape(3,-1).sum(1)+F.sum(0)
  U=U.reshape(3,-1).T
  grad=U[elem].transpose(0,2,1)[:,None]@B
  stress=mu*(grad+grad.swapaxes(-1,-2))+la*np.trace(grad,axis1=-2,axis2=-1)[:,:,None,None]*np.eye(3)
  return stress,U,np.linalg.norm(err)/np.linalg.norm(F.sum(0))
 stress,U,err=static(F)
 vm=np.sqrt(1.5*((stress-np.trace(stress,axis1=-2,axis2=-1)[:,:,None,None]*np.eye(3)/3)**2).sum((2,3)))/1e6
 if rot:
  S=static(Fc)[0]
  kg=A(((B@S)@(dv[:,:,None,None]*B.swapaxes(-1,-2))).sum(axis=1))
  K=K+sp.block_diag([kg,kg-om**2*M,kg-om**2*M],format='csc')
 del lu
 K=cut(K);MM=cut(MM)
 val,V=eigsh(K,8,M=MM,sigma=0,which='LM',tol=1e-8,v0=np.random.default_rng(17).normal(size=len(free)))
 freq=np.sqrt(val)/(2*np.pi)
 assert min(val)>0
 evres=max(np.linalg.norm(K@V-MM@V*val,axis=0)/np.linalg.norm(MM@V*val,axis=0))
 mode=np.zeros((3*nd,8));mode[free]=V
 mode=mode.reshape(3,nd,8)
 if n==12 and site=='iso':
  np.savez('work/'+name+'modes.npz',coords=xyz,labels=labels,shapes=mode,stress=vm.max(axis=1).reshape(l,m,n))
 peak=vm.max();sy=prop('yield_MPa');su=prop('UTS_MPa');se=prop('fatigue_limit_RT_1e7_MPa',20)*su/prop('UTS_MPa',20)
 return dict(row=name,site=site,mesh=f'{n}x{m}x{l}',nodes=nd,volErrorPct=100*(vol*1e9/float(row['volume_mm3'])-1),mass_kg=rho*vol,Ft_N=Ft,spin_N=np.linalg.norm(Fc.sum(0)),T_C=T,E_GPa=E/1e9,peak_MPa=peak,disp_mm=1000*max(np.linalg.norm(U,axis=1)),Sy=sy,Sut=su,Se=se,ny=sy/peak,ng=2/peak/(1/se+1/su),ns=2/peak/(1/se+1/sy),ng75=2/peak/(1/(.75*se)+1/su),balance=err,eigenResidual=evres,**{f'f{i+1}':v for i,v in enumerate(freq)},seconds=time.time()-st)
if __name__=='__main__':
 n,m,l=map(int,sys.argv[1:4]);site=sys.argv[4]
 with open(f'outputs/Design7_{site}_{n}_{l}.csv','w',newline='') as out:
  writer=None
  for j in range(30):
   try:
    z=solve(j,n,m,l,site)
    if writer is None:writer=csv.DictWriter(out,z);writer.writeheader()
    writer.writerow(z);out.flush();print(j,z['row'],*[round(z[t],4) for t in ['volErrorPct','peak_MPa','ng','f1','seconds']],flush=True)
   except Exception as ex:print('ERROR',j,repr(ex),flush=True)

