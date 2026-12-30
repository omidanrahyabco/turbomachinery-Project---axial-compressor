from pathlib import Path
import csv,sys,subprocess,os
case=sys.argv[1]
b=Path.cwd()
assert (b/(case+'.res')).exists()
cse=Path('extract.cse').read_text().split('!$pr=')[0]+r'''!($u2,$u)=evaluate("massFlowAve(Velocity in Stn Frame u)\@OUTLET");
!($v2,$u)=evaluate("massFlowAve(Velocity in Stn Frame v)\@OUTLET");
!($w2,$u)=evaluate("massFlowAve(Velocity in Stn Frame w)\@OUTLET");
!($x2,$u)=evaluate("massFlowAve(X)\@OUTLET");
!($y2,$u)=evaluate("massFlowAve(Y)\@OUTLET");
!open(OUT, ">@dest@"); print OUT "$m1,$m2,$p1,$t1,$p2,$t2,$ps,$u2,$v2,$w2,$x2,$y2\n"; close(OUT);
'''
f=b/(case+'.raw')
script=Path(case+'.cse');script.write_text(cse.replace('@dest@',f.as_posix()))
with open(case+'.postlog','w') as log:subprocess.run([os.environ['AWP_ROOT242']+'/CFX/bin/cfx5post.exe','-batch',script.name,case+'.res'],stdout=log,stderr=log,check=True)
import math
m1,m2,p1,t1,p2,t2,ps,u,v,w,x,y=map(float,f.read_text().strip().split(','))
d=dict(case=case,inlet_kg_s=m1,outlet_kg_s=m2,mass_imbalance_pct=100*abs(m1+m2)/max(abs(m1),1e-10),inlet_total_kg_s=m1*36,Pt_in=p1,Tt_in=t1,Pt_out=p2,Tt_out=t2,Ps_out=ps)
if m1>0 and m2<0 and min(p1,t1,p2,t2)>0 and t2>t1:
 pr=p2/p1;tr=t2/t1
 d.update(PR=pr,TR=tr,eta=(pr**((8314.462618/28.96)/1004.4)-1)/(tr-1),alpha_out_deg_approx=math.degrees(math.atan2((v*x-u*y)/math.hypot(x,y),w)),corrected_flow=m1*36*math.sqrt(t1/288.15)*101325/p1)
with open(case+'.csv','w',newline='') as out:
 wr=csv.DictWriter(out,d);wr.writeheader();wr.writerow(d)
print(d)
