import sys,csv,os
from pathlib import Path as P
import numpy as np
w=P('work').resolve()
u=w/'review/Final-Organized-1/Final-4-Update'
d=u/'Design7';r=d/'results'
sys.path.extend(map(str,[w/'checklib',w/'plots',d/'meanline',d/'inputs']))
def num(x):
 try:return float(x)
 except:return x
def read(n,base=r):
 return [{k:num(v) for k,v in a.items()} for a in csv.DictReader(open(base/(n+'.csv'),encoding='utf-8-sig'))]
a=read('rows_iso');g=read('geometry');b=read('blade_thickness',d/'inputs');h=read('rows_tehran_hot');c=read('comparison',u/'Results5')
def v(a,k):return np.array([x[k] for x in a])
from gas import air
from site_conditions import SITES,derived
gas=air(derived(SITES['iso'])['x_vapour'])
def hs(x,i,t='t'):
 T=x['T'+t+str(i)];p=x['p'+t+str(i)]
 return gas.s(T,p)-gas.s(288.15,101325),(gas.h(T)-gas.h(288.15))/1000
if __name__!='__main__':sys.exit if False else None
else:
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 N='#102F49';B='#17699A';G='#007F7D';O='#C45B1C'
 plt.rcParams.update({'font.size':9,'axes.edgecolor':'#a6bbc8','axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':N,'text.color':N,'axes.titleweight':'bold','axes.titlecolor':N,'axes.titlesize':10,'xtick.color':N,'ytick.color':N,'axes.prop_cycle':plt.cycler(color=[B,O,G,N,'#805795'])})
 def axes(n=2,z=2.65):
  f,ax=plt.subplots(1,n,figsize=(8.2,z),layout='constrained',squeeze=False)
  for m in ax[0]:m.grid(color='#DCE6EC',lw=.6);m.set_axisbelow(True)
  return ax[0]
 def end(n):
  plt.savefig(w/(n+'.png'),dpi=245);plt.close()
 def line(m,x,y,t,l='',col=None):m.plot(x,y,'o-',ms=3,lw=1.6,label=l,color=col);m.set_title(t)
 def leg(m):m.legend(frameon=False,fontsize=8)
 def triangle(m,x):
  m.set_aspect('equal');m.set(xlim=(-10,256),ylim=(-25,374),xticks=[0,100,200],yticks=[0,100,200,300])
  m.tick_params(labelsize=7,pad=1)
  m.set_title(x['row'],pad=1)
  def arrow(p,q,col,sty='-'):
   m.annotate('',q,p,arrowprops=dict(arrowstyle='-|>',lw=1.6,color=col,mutation_scale=10,linestyle=sty,shrinkA=0,shrinkB=0))
  if x['U']:arrow((0,0),(0,x['U']),N)
  for i,sty in [('1','--'),('2','-')]:
   p=x['cx'+i],x['ct'+i]
   arrow((0,0),p,B if i=='1' else G,sty)
   if x['U']:arrow((0,x['U']),p,O,sty)
   m.text(*p,' '+i,fontsize=8)
 for j in range(5):
  f,aa=plt.subplots(2,4,figsize=(8.2,4.55),layout='constrained',gridspec_kw={'width_ratios':[1,1,1,1.54]})
  for k in range(3):
   i=3*j+k+1
   for z in (0,1):
    m=aa[z,k];m.grid(color='#DFE9EF');triangle(m,a[2*i-1+z])
  for z in [0,1]:
   m=aa[z,3];m.grid(color='#DFE9EF')
   for i in range(3*j+1,3*j+4):
    x,y=a[2*i-1:2*i+1];p=np.array([hs(x,1,'t' if not z else ''),hs(x,2,'t' if not z else ''),hs(y,2,'t' if not z else '')])
    m.plot(*p.T,'o-',lw=1.7,ms=3,label=str(i))
   m.set_title(['Total h  /  kJ kg⁻¹','Static h  /  kJ kg⁻¹'][z]);m.tick_params(labelsize=7);m.legend(fontsize=6,frameon=False);m.set_xlabel('Δs   J kg⁻¹ K⁻¹',fontsize=8)
  end('atlas'+str(j))
 m,n=axes(2,2.9)
 for y in [a[1::2],a[2::2]]:
  m.scatter(v(y,'pt2')/1e6,v(y,'Tt2'),s=16,label=y[0]['row'][0]+' exit')
 m.set(xlabel='Total pressure  /  MPa',ylabel='Total temperature  /  K');leg(m)
 for t,l in [('t','Total'),('','Static')]:
  p=np.array([hs(a[0],1,t)]+[hs(x,2,t) for x in a]);line(n,*p.T,'Mollier diagram',l)
 n.set(xlabel='Δs  /  J kg⁻¹ K⁻¹',ylabel='Δh  /  kJ kg⁻¹');leg(n);end('hs')
 m,n=axes();triangle(m,a[0]);m.set(xlabel='Axial  /  m s⁻¹',ylabel='Swirl  /  m s⁻¹')
 for key,l in [('M1','Relative mean'),('Mtip','Tip estimate'),('M1_abs','Absolute mean')]:line(n,range(1,16),v(a[1::2],key),'Rotor inlet Mach number',l)
 n.axhline(1,color=N,ls=':');leg(n);n.set_xlabel('Stage');end('ig')
 m,n=axes()
 for t,lab in [(a,'ISO'),(h,'Hot Tehran')]:
  for i,k in enumerate(['DH','DF']):
   z=[m,n][i];line(z,range(1,31),v(t[1:],k),['de Haller ratio','Diffusion factor'][i],lab);z.set_xlabel('Row index   ·   1 = R1, 2 = S1')
 for z,y in zip([m,n],[.72,.6]):z.axhline(y,c=N,ls=':');leg(z)
 end('diff')
 m,n=axes()
 for j in range(1,4):
  q=[t for t in read('loop_history_clearance') if t['point']=='ISO-calibration-'+str(j)]
  for z,k,t in [(m,'max_gap_change_mm','Maximum gap change  /  mm'),(n,'PR','Pressure ratio')]:
   line(z,v(q,'iteration'),v(q,k),t,'Pass '+str(j));z.set_xlabel('Inner iteration')
 m.set_yscale('log');m.axhline(.001,c=N,ls=':');leg(n);end('loop')
 m,=axes(1,2.9)
 for i,x in enumerate(g):
  xx=[x['x_in'],x['x_out']];m.fill_between(xx,[x['hub_in'],x['hub_out']],[x['tip_in'],x['tip_out']],color=B if i%2==0 else O)
  if not i%2:m.text(xx[0],1410,str(i//2+1),fontsize=8)
 m.fill_between([-210,-30],786,1376,color=G);m.text(-225,1410,'IGV',fontsize=8)
 m.set(ylim=(735,1460),xlabel='Axial station  /  mm',ylabel='Radius  /  mm');end('ann')
 m,n=axes()
 for j,z in enumerate([m,n]):
  for rpm in [2550,2700,2850,3000,3150]:
   q=[t for t in read('speedlines') if t['point']=='iso' and t['rpm']==rpm]
   line(z,v(q,'corrected_mdot'),v(q,['PR','eta_is'][j]),['Pressure ratio','Isentropic efficiency'][j],str(rpm))
  z.set_xlabel('Corrected air flow  /  kg s⁻¹');z.scatter([744.647],[[25,.86443][j]],s=60,c=N,marker='*',zorder=5)
 leg(m);end('maps')
 m,n=axes()
 for z,k,l in [(m,'PR','Pressure ratio'),(n,'eta_is','Isentropic efficiency')]:
  t=[x for x in read('speedlines') if x['point']=='iso' and x['rpm']==3000]
  line(z,(v(t,'mdot')/744.646934-1)*100,v(t,k),l);z.axvline(0,ls='--',c=N);z.set_xlabel('Change from ISO flow  /  %')
 end('local')
 m,n=axes()
 for s,lab in zip(['iso','tehran_cold','tehran_hot'],['ISO','Cold','Hot']):
  t=read('clearance_materials_'+s)
  for z,k,l in [(m,'hot_mm','Running clearance  /  mm'),(n,'T_blade_C','Blade temperature estimate  /  °C')]:
   line(z,range(1,16),v(t[::2],k),l,lab);z.set_xlabel('Rotor number')
 leg(n);m.axhline(.6,c=N,ls=':');end('gap')
 m,n=axes()
 t=read('modal_comparison');q=[x for x in t if x['source_version']=='Trial']
 for y,dy,col,l in [(q,.17,G,'Revised'),([next(x for x in t if x['row']==i['row']) for i in q],-.17,B,'Original')]:
  m.barh(np.arange(7)+dy,v(y,'margin_pct'),height=.34,color=col,label=l)
 m.set_yticks(range(7),v(q,'row'));m.set_xlabel('Nearest separation  /  %');leg(m)
 n.plot([2500,3100],[2500*80/60,3100*80/60],label='80 per revolution');n.axhline(3764.95,c=O,label='Frozen R5 mode');n.set(xlabel='Shaft speed  /  rpm',ylabel='Frequency  /  Hz');leg(n);end('mode')
 m,n=axes()
 for j,x in enumerate([m,n]):
  for K in [1,1.5]:
   q=[i for i in read('disc_screen') if i['site']=='tehran_hot' and i['deltaT_K']==60 and i['Kt']==K]
   line(x,range(1,16),v(q,['yield_ratio','Goodman_MPa'][j]),['Yield strength / peak stress','Goodman equivalent  /  MPa'][j],'Kt = '+str(K));x.set_xlabel('Disc number')
  leg(x)
 m.axhline(1,c=N,ls=':');end('fat')
 from scipy.spatial import cKDTree
 for row in ['R1','R2']:
  sec=np.loadtxt(d/('cfd/geometry/'+row+'_sections.txt'));xx,yy,zz=sec[sec[:,0]==6,2:].T/1000
  rad=np.hypot(yy,zz);arc=np.arctan2(zz,yy);pitch=2*np.pi/g[0 if row=='R1' else 2]['count']
  f,aa=plt.subplots(2,2,figsize=(8.2,4.6),layout='constrained',sharex=True,sharey=True)
  for j,site in enumerate(['iso','tehran_hot']):
   X,Y,Z,p,M=np.loadtxt(u/('Run'+row)/site/'field.csv',delimiter=',',skiprows=6,usecols=range(5)).T
   R=np.hypot(Y,Z);A=np.arctan2(Z,Y)
   grid=cKDTree(np.vstack([np.c_[X,R,1.08*(A+k*pitch)] for k in [-1,0,1]]))
   x,y=np.meshgrid(np.linspace(min(xx)-.025,max(xx)+.025,350),np.linspace(-.78,.78,215))
   dist,ix=grid.query(np.c_[x.ravel(),np.interp(x.ravel(),xx[:49],rad[:49]),1.08*pitch*y.ravel()],k=10)
   wt=1/(dist**2+1e-8);wt/=wt.sum(axis=1)[:,None]
   for k,field in enumerate([M,p/1000]):
    z=aa[j,k];q=(wt*field[ix%len(X)]).sum(axis=1).reshape(x.shape)
    im=z.pcolormesh(x*1000,y,q,cmap=['viridis','inferno'][k],shading='auto',vmin=[.25,55 if row=='R1' else 85][k],vmax=[1.5,130 if row=='R1' else 180][k])
    for l in [-1,0,1]:z.fill(xx*1000,arc/pitch+l,color='white',ec=N,lw=.65)
    z.set_ylim(-.78,.78);z.set_xlim(x.min()*1000,x.max()*1000);z.set_title(['Relative Mach','Static pressure  /  kPa'][k] if not j else '')
    if not k:z.set_ylabel(['ISO','Hot Tehran'][j]+'   ·   pitch')
    if j:z.set_xlabel('Axial station  /  mm')
    f.colorbar(im,ax=z,shrink=.9)
  end(row)

