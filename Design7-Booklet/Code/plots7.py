from result7 import *
exec('if True:\n'+(w/'fig.py').read_text(encoding='utf8').split('else:\n import matplotlib')[1].split(' for j in range(5):')[0].replace('\n matplotlib.use',' import matplotlib\n matplotlib.use'))
ref=read('Refinement',out)
m,n=axes()
for case,label in [(mn,'ISO'),(mh,'Tehran hot')]:
 for z,subgroup,title in [(m,case[::2],'Rotor separation  /  %'),(n,case[1::2],'Stator separation  /  %')]:
  line(z,range(1,16),v(subgroup,'gap'),title,label);z.set_xlabel('Stage');z.axhline(5,color=N,ls=':')
leg(m);end('margin7')
m,n=axes()
rpm=np.arange(2880,3120)
m.plot(rpm,rpm*191/60,label='R11 passing',c=N)
for z,lbl,col in zip(ref[:2],['Hot','ISO'],[O,B]):
 m.axhline(z['f7'],color=col,label=lbl)
 m.scatter(z['f7']*60/191,z['f7'],c=col)
m.set(xlabel='Shaft speed  /  rpm',ylabel='Frequency  /  Hz',title='S11 mode 7');leg(m)
q=np.linspace(.94,1.06,600)
for damping in [.005,.01,.02]:n.plot(q,1/np.hypot(1-q*q,2*damping*q),label=f'{damping*100:g}%')
n.axvline(9550/ref[0]['f7'],color=O,ls=':');n.set(title='Harmonic amplification',xlabel='Forcing / natural frequency',ylabel='Dynamic / static response');leg(n);end('s11')
m,n=axes()
for t,lbl in [(iso,'ISO'),(hot,'Tehran hot')]:
 line(m,range(1,16),v(t[::2],'peak_MPa'),'Rotor peak  /  MPa',lbl)
 line(n,range(1,16),v(t[::2],'ng'),'Goodman factor',lbl)
for z in [m,n]:leg(z);z.set_xlabel('Stage')
n.axhline(1,c=N,ls=':');end('ng7')
m,n=axes()
for z,x in [(m,iso[12]),(n,hot[4])]:
 for key,label,col in [('Sut','Goodman',B),('Sy','Soderberg',G)]:
  z.plot([0,x[key]],[x['Se'],0],label=label,c=col)
 z.plot([0,x['Sut']],[.75*x['Se'],0],ls='--',c=B,label='75% fatigue strength')
 vm=x['peak_MPa']/2
 z.plot([0,vm],[0,vm],c=O);z.scatter(vm,vm,c=O,zorder=5)
 z.set(xlabel='Mean stress  /  MPa',ylabel='Amplitude  /  MPa',title=x['row']+('   ISO' if x==iso[12] else '   Tehran hot'));leg(z)
end('goodman')
m,n=axes()
for z,case,k in [(m,'R7',0),(n,'S11',6)]:
 f=np.load(w/(case+'modes.npz'));L=f['labels'];X=f['coords'];modes=f['shapes'];U=np.linalg.norm(modes[:,:,k],axis=0);s=L[0]
 pc=z.contourf(X[s,0]*1000,np.hypot(X[s,1],X[s,2])*1000,U[s]/U.max(),levels=np.linspace(0,1,21),cmap='viridis')
 z.set(title=case+'   mode '+str(k+1),xlabel='Axial station  /  mm',ylabel='Radius  /  mm')
 z.figure.colorbar(pc,ax=z,ticks=[0,.5,1])
end('shape')
m,n=axes()
for q,x in enumerate([a,h]):
 ps=v(x[1::2],'p2')/1000;dp=v(x[2::2],'p2')/1000-ps
 line(m,range(1,16),dp,'Stator pressure recovery  /  kPa',['ISO','Tehran hot'][q])
 line(n,range(1,16),v(x[1::2],'inc'),'Rotor incidence  /  degrees',['ISO','Tehran hot'][q])
for z in [m,n]:leg(z);z.set_xlabel('Stage')
end('sta')
from collections import defaultdict
sweep={}
for src in ['TehranSweep']:
 for x in read(src,out):sweep[x['T_C']]=x
t=sorted(sweep.values(),key=lambda x:x['T_C']);print(v(t,'T_C'));write('TemperatureRating',t)
for k,params in enumerate([[('MW_net','Generator output  /  MW'),('MW_comp','Compressor demand  /  MW'),('air','Air flow  /  kg s⁻¹'),('HR','Heat rate  /  kJ kWh⁻¹')],[('PR','Pressure ratio'),('exit_C','Discharge  /  °C'),('eta_is','Isentropic efficiency  /  %'),('min_gap_mm','Minimum running gap  /  mm')]]):
 fig,aa=plt.subplots(2,2,figsize=(8.2,4.8),layout='constrained')
 for z,(key,title) in zip(aa.ravel(),params):
  z.grid(color='#dce7ee',lw=.55);z.set_xlabel('Inlet temperature  /  °C')
  line(z,v(t,'T_C'),v(t,key)*(100 if key=='eta_is' else 1),title,col=G if key in ['air','PR','eta_is','MW_net'] else B)
  z.ticklabel_format(style='plain',useOffset=False,axis='y')
 end('thermal'+str(k))


