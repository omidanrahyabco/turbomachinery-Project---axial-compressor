from fig import *
out=P("outputs")
iso=read("Design7_iso_16_2",out);hot=read("Design7_tehran_hot_16_2",out);coarse=read("Design7_iso_12_1",out)
assert len(iso)==len(hot)==len(coarse)==30
def orders(j):
 if j%2==0:yield from [('EO'+str(i),i) for i in range(1,9)]
 for k in [j-1,j+1]:
  if k>=30:continue
  name,n=(g[k]['row'],int(g[k]['count'])) if k>=0 else ('IGV',40)
  for h1 in [1,2]:yield name+'x'+str(h1),n*h1
def score(x,j):
 ret=[]
 for label,order in orders(j):
  for i in range(1,9):
   fm=x['f'+str(i)];fe=order*50;dist=100*abs(fm/fe-1)
   ret.append(dict(row=x['row'],site=x['site'],mode=i,source=label,order=order,fm=fm,fe=fe,gap=dist,cross=60*fm/order,ND=min(order%g[j]['count'],(-order)%g[j]['count'])))
 return sorted(ret,key=lambda y:y['gap'])
def write(file,x):
 with open(out/(file+'.csv'),'w',newline='') as f:
  writer=csv.DictWriter(f,x[0]);writer.writeheader();writer.writerows(x)
allorders=[z for case in [iso,hot] for j,x in enumerate(case) for z in score(x,j)]
mn=[score(x,j)[0] for j,x in enumerate(iso)];mh=[score(x,j)[0] for j,x in enumerate(hot)]
def diff(key):return 100*abs(v(coarse,key)/v(iso,key)-1)
if __name__=='__main__':
 write('OrderScreen',allorders)
 for x in [mn,mh]:
  print('flags',len([q for q in x if q['gap']<5]))
  for q in sorted(x,key=lambda z:z['gap'])[:6]:print(q['row'],q['mode'],q['source'],round(q['fm'],1),q['fe'],round(q['gap'],3))
 for t in ['f1','f8','peak_MPa']:print(t,diff(t).max(),np.argmax(diff(t)),np.median(diff(t)))
 for case in [iso,hot]:
  for k in ['ng','ng75','ns','ny','peak_MPa','volErrorPct','balance','eigenResidual']:
   q=min(case,key=lambda y:y[k]) if k.startswith('n') else max(case,key=lambda y:abs(y[k]))
   print(k,q['row'],q[k])
 print('closest',mn[21],mh[21])

