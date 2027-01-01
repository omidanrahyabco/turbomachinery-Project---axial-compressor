from fig import *
import textwrap
exec('if True:\n'+(w/'fig.py').read_text(encoding='utf8').split('else:\n import matplotlib')[1].split(' for j in range(5):')[0].replace('\n matplotlib.use',' import matplotlib\n matplotlib.use'))
plt.rcParams.update({'axes.spines.left':False,'font.size':8.5,'axes.titlesize':9,'axes.titlepad':5})
for i in range(1,16):
 x,y=a[2*i-1:2*i+1]
 fig=plt.figure(figsize=(8.5,4.75),layout='constrained')
 sub=fig.subfigures(2,1,height_ratios=[1.22,1])
 top=sub[0].subplots(1,4,gridspec_kw={'width_ratios':[.8,.8,1.18,1.18]})
 bot=sub[1].subplots(1,4)
 for m in list(top)+list(bot):
  m.grid(color='#dce7ee',lw=.55);m.tick_params(labelsize=7,pad=2)
 for m,q in zip(top[:2],[x,y]):triangle(m,q)
 for m,k,t in zip(top[2:],['t',''],['Total h','Static h']):
  p=np.array([hs(x,1,k),hs(x,2,k),hs(y,2,k)])
  for j,col in enumerate([B,O]):m.plot(*p[j:j+2].T,'o-',color=col,lw=2,ms=3)
  m.set_title(t+'  /  kJ kg⁻¹');m.set_xlabel('Δs   J kg⁻¹ K⁻¹',fontsize=7,labelpad=0);m.locator_params(axis='x',nbins=3);m.margins(.12)
 for j,(m,title) in enumerate(zip(bot,['Pressure  /  kPa','Temperature  /  K','Speed  /  m s⁻¹','Mach number'])):
  m.set_title(title);m.set_xticks([0,1,2],['Inlet','Rotor','Stator'])
  for k in [0,1]:
   def get(q,ix):
    if j<2:return q[['p','T'][j]+('t' if k else '')+ix]/(1000 if j==0 else 1)
    V=q['W'+ix] if k else np.hypot(q['cx'+ix],q['ct'+ix])
    return V if j==2 else V/gas.a(q['T'+ix])
   vals=[get(x,'1'),get(x,'2')]+([] if k and j>=2 else [get(y,'2')])
   m.plot(range(len(vals)),vals,'o-' if not k else 's--',color=B if not k else O,lw=1.65,ms=3.3)
  if j==3:
   m.scatter(0,x['Mtip'],c=G,marker='D',s=19,zorder=5)
   if i<=3:m.axhline(1,c=N,lw=.9,ls=':')
  m.margins(.13)
 end('sheet'+str(i))
prof=read('profiles',u/'Results5')
for row in ['R1','R2']:
 m,n=axes(2,2.8)
 for z in [m,n]:
  for site,label in [('iso','ISO'),('tehran_hot','Tehran hot')]:
   ar=[x for x in prof if x['row']==row and x['site']==site and x['span']==.5 and x['pitch']==.25]
   t=v(ar,'x_c');q=v(ar,'Mrel');z.plot(t,q if z==m else v(ar,'p_Pa')/1000,lw=1.7,label=label)
   if z==m and site=='iso':
    ix=np.where((q[:-1]>=1)&(q[1:]<1))[0]
    for k in ix:
     xc=t[k]+.01*(q[k]-1)/(q[k]-q[k+1]);print(row,xc)
     z.scatter(xc,1,color=N,zorder=4)
  z.set_xlabel('Axial chord fraction');z.set_title('Relative Mach number' if z==m else 'Static pressure  /  kPa')
 m.axhspan(1,1.45,color='#FFE6C9',alpha=.5);m.axhline(1,c=N,ls=':');leg(n);end('sonic'+row)
fig,aa=plt.subplots(1,3,figsize=(8.3,2.6),layout='constrained')
for j,m in enumerate(aa):
 m.set(xticks=[],yticks=[]);m.spines[:].set_visible(False);m.set_title(['Local separation','Rotating stall','Surge'][j])
 if j==0:
  x=np.linspace(0,1,100);y=.27*np.sin(np.pi*x)
  m.fill_between(x,y-.08,y,color=N)
  for h1 in [.02,.11,.22,.36]:m.plot(x,y+h1+np.clip(x-.48,0,1)**1.4*.55,c=B)
  m.annotate('',(.58,.27),(.88,.24),arrowprops=dict(connectionstyle='arc3,rad=-.5',arrowstyle='->',color=O,lw=2))
  m.set_ylim(-.2,.77);m.set_xlabel('Backflow near one surface')
 elif j==1:
  from matplotlib.patches import Wedge
  m.set_aspect('equal');m.set(xlim=(-1.18,1.18),ylim=(-1.18,1.18))
  for k in range(24):m.add_patch(Wedge((0,0),1,k*15,k*15+13,width=.4,color=O if k in [2,3,4,5] else B))
  m.annotate('',(-.46,1.04),(.86,.78),arrowprops=dict(connectionstyle='arc3,rad=.32',arrowstyle='->',color=N,lw=1.8))
  m.set_xlabel('A sector moves around the annulus')
 else:
  t=np.linspace(0,5*np.pi,240);m.plot(t,np.sin(t),color=B);m.plot(t,np.cos(t),color=O);m.axhline(0,lw=.8,c=N);m.set_xlabel('System pressure and flow vs time')
end('instab')

