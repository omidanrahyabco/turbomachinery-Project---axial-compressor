from pathlib import Path as P
import csv
def read(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def save(n,d):
 with open('results/'+n+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,d[0]);w.writeheader();w.writerows(d)
cnt={'IGV':40,**{x['row']:int(x['count']) for x in read('inputs/blade_thickness.csv')}};names=list(cnt);nd=[];res=[]
for k in ['R1','R2','R3','R5','R7','R8','R10','S11']:
 b=P('../Study37' if k=='R10' else '../Final-4')
 for opt in (['Mechanical','Trial'] if k!='S11' else ['Mechanical']):
  p=b/opt/'results';f=read(p/(k+'_campbell.csv'))[-1];st=read(p/(k+'_static.csv'))[0];assert float(f['rpm'])==(1 if k=='S11' else 3000)
  j=names.index(k);orders=[('EO'+str(i),i) for i in range(1,9)] if k[0]=='R' else []
  orders+=[(n+'x'+str(h),cnt[n]*h) for n in (names[j-1],names[j+1]) for h in [1,2]]
  scores=[]
  for source,o in orders:
   for mode in range(1,9):
    hz=float(f[f'f{mode}_Hz']);gap=100*abs(hz/(o*50)-1);limit=10 if mode<=3 and o<=4 else 5
    a=dict(row=k,source_version=opt,excitation=source,ND=min(o%cnt[k],(-o)%cnt[k]),mode=mode,Hz=hz,forcing_Hz=o*50,margin_pct=gap,threshold=limit,excess_points=gap-limit,constant_mode_crossing_rpm=60*hz/o if hz<=50*o else '')
    nd.append(a);scores.append(a)
  res.append(dict(**min(scores,key=lambda x:x['excess_points']),f1_Hz=f['f1_Hz'],flags=sum(x['excess_points']<0 for x in scores),static_peak_MPa=float(st['max_von_mises'])/1e6))
save('modal_comparison',res);save('orders_ND',nd)
for x in res:
 if x['source_version']=='Trial' or x['row']=='S11':print(x['row'],x['excitation'],x['mode'],round(x['margin_pct'],2),x['flags'])

