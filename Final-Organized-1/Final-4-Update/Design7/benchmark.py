from pathlib import Path
import sys,csv,math,zipfile,statistics
sys.path[:0]=['meanline','inputs']
import model as M
from gas import air
def save(n,data):
 with open('results/'+n+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,data[0]);w.writeheader();w.writerows(data)
with zipfile.ZipFile('reference/Mehrabad.zip') as z:
 epw=z.read(next(p for p in z.namelist() if p.endswith('.epw'))).decode('latin1').splitlines()
assert len(epw)==8768 and '407540' in epw[0]
weather=[]
for m in [0]+list(range(1,13)):
 v=[x.split(',') for x in epw[8:] if not m or int(x.split(',')[1])==m]
 assert all(0<=float(x[8])<=100 for x in v)
 weather.append(dict(month=m,hours=len(v),RH_pct=statistics.mean(float(x[8]) for x in v),T_C=statistics.mean(float(x[6]) for x in v),p_Pa=statistics.mean(float(x[9]) for x in v)))
save('Mehrabad_weather',weather)
# NASA TP-2597 Tables I, III and V, RP6 (50 percent), cm. No preswirl.
table=[
('R1',28,12.509,25.613,14.867,24.973,52.33,35.29,7.585,.407,5.460,1.714,42.43,64.13),
('S1',34,15.156,24.846,16.279,24.826,40.38,-10.47,5.508,.329,5.296,1.472,46.46,37.03),
('R2',32,16.487,24.778,17.556,24.300,52.48,37.09,5.958,.362,4.198,1.468,47.87,63.49),
('S2',46,17.706,24.206,18.308,24.193,39.83,-9.89,3.978,.274,3.836,1.39,47.75,40.01),
('R3',39,18.420,24.183,18.951,23.769,53.80,37.,4.62,.310,3.258,1.356,49.35,64.76),
('S3',54,19.04,23.680,19.441,23.660,40.48,-10.30,3.371,.265,3.252,1.36,47.40,40.15)]
gas=air(0.);T=288.15;p=101325.;omega=16042.3*math.pi/30
def sim(m,gap):
 h=gas.h(T);pt=.98*p;ct=0.;st={}
 for j,(name,n,ri,ti,ro,to,k1,k2,c,t,ax,sig,kh,kt) in enumerate(table):
  rot=name[0]=='R';sg=-1 if rot else 1;M.RM=c/100*n/(2*math.pi*sig)
  row=M.Row(name,rot,k1*sg,k2*sg,0,n,c/100,ax/100,t/c,ri/100,ti/100,ro/100,to/100,gap/1000,.04+.01*j,.05+.01*j)
  row.k1_span=lambda r:sg*(kh+(kt-kh)*(r*100-ri)/(ti-ri))
  try:h2,pt,ct,d=M.run_row(gas,row,st,m,h,pt,ct,omega,M.Settings())
  except M.Choke:return name+' choke',None,None
  if rot:st['dh_stage']=h2-h
  h=h2
 isen=gas.T_s0(gas.s(T,p)+gas.R*math.log(pt/101325))
 return 'computed',pt/p,(gas.h(isen)-gas.h(T))/(h-gas.h(T))
out=[]
for gap in [.2,.4,.6]:
 for m in [26,27,28,29,29.71,30,31,32,29.71*1.091]:
  status,pr,eta=sim(m,gap)
  out.append(dict(flow_kg_s=m,gap_assumed_mm=gap,status=status,PR=pr,eta=eta,design_PR=4.474 if m==29.71 else '',design_eta=.799 if m==29.71 else '',test_flow_from_9p1pct=29.71*1.091,test_reference_eta_approx=.779))
save('NASA74A',out)
print(weather[0],out[13],out[-1])
print('stack',.98*1.743*1.654*1.581,1.209*1.181*1.159)
