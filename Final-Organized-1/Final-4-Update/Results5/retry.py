import os,sys,csv,time,json,math,re,subprocess as sp
from pathlib import Path as P
root=P.cwd();bin=P(os.environ['AWP_ROOT242'])/'CFX/bin'
def solve(row,case):
 d=root/('Run'+row)/case
 b=json.load(open(d/'info.json'))['bc']
 y=next(x for x in csv.DictReader(open(root/'Design7/results'/('rows_'+case+'.csv'))) if x['row']==row)
 f=lambda k:float(y[k])
 a=(float(b['r_hub_in_mm'])+float(b['r_tip_in_mm']))/2000
 mid=.13431 if row=='R1' else .67916
 frac=f'(0.5+0.5*tanh((x-{mid} [m])/0.06 [m]))'
 def val(k,u):return f"({f(k+'1')} [{u}]+{f(k+'2')-f(k+'1')} [{u}]*{frac})"
 c=(root/'Run37/axial.ccl').read_text()
 for key,v in [('U',val('cx','m s^-1')),('V','-1*'+val('ct','m s^-1')+'*z/sqrt(y^2+z^2)'),('W',val('ct','m s^-1')+'*y/sqrt(y^2+z^2)'),('Relative Pressure',val('p','Pa')),('Temperature',val('T','K'))]:
  c=re.sub('        '+key+' = .*','        '+key+' = '+v,c)
 (d/'init.ccl').write_text(c)
 def run(exe,args,log):
  with open(d/log,'w') as out:return sp.run([bin/exe]+args,cwd=d,stdout=out,stderr=out).returncode
 if not (d/'rotor_001.out').exists():
  print('start',row,case,time.ctime(),flush=True)
  run('cfx5solve.exe',['-def','rotor.def','-ccl','init.ccl','-par-local','-partition','4','-batch'],'retry.log')
 if not (d/'rotor_001.res').exists():return print('no res',row,case,flush=True)
 text=(d/'rotor_001.out').read_text(errors='ignore')
 s=(root/'Run37/extract.cse').read_text().split('!$pr=')[0]
 for name,expr in [('ax','Velocity in Stn Frame u'),('vy','Velocity in Stn Frame v'),('vz','Velocity in Stn Frame w'),('y','Y'),('z','Z')]:
  s+='!($'+name+',$u)=evaluate("massFlowAve('+expr+')\\@OUTLET");\n'
 s+='!open(OUT, ">'+d.as_posix()+'/raw.csv"); print OUT "$m1,$m2,$p1,$t1,$p2,$t2,$ps,$ax,$vy,$vz,$y,$z\\n"; close(OUT);\n'
 exp=(root/'Run37/flow20.cse').read_text().replace('Rotor37',row+case.replace('_',''))
 s+=re.sub('Export File = .*','Export File = '+d.as_posix()+'/field.csv',exp)
 (d/'extract.cse').write_text(s)
 run('cfx5post.exe',['-batch','extract.cse','rotor_001.res'],'post.log')
 m,n,p,t,p2,t2,ps,ax,vy,vz,Y,Z=map(float,(d/'raw.csv').read_text().split(','))
 eta=lambda pr,tr:(pr**(8314.462618/28.96/1004.4)-1)/(tr-1)
 pr=p2/p;pm=f('pt2')/f('pt1');em=eta(pm,f('Tt2')/f('Tt1'));et=eta(pr,t2/t)
 r=dict(row=row,case=case,converged='All target criteria reached' in text,iterations=re.findall('OUTER LOOP ITERATION = +([0-9]+)',text)[-1],imbalance=abs(m+n)/m*100,flow=m*int(b['blades']),ML_flow=float(b['mdot_passage_kg_s'])*int(b['blades']),Pt_in=p,Tt_in=t,Pt_out=p2,Tt_out=t2,p_out=ps,PR=pr,ML_PR=pm,PR_diff_pct=100*(pr/pm-1),eta=et,ML_eta=em,eta_diff_pts=100*(et-em),angle=math.degrees(math.atan2((Y*vz-Z*vy)/math.hypot(Y,Z),ax)),ML_angle=math.degrees(math.atan2(f('ct2'),f('cx2'))))
 with open(d/'summary.csv','w',newline='') as out:
  wr=csv.DictWriter(out,r);wr.writeheader();wr.writerow(r)
 print(r,flush=True)
if __name__=='__main__':
 import traceback
 for row in ['R2']:
  for site in ['iso','tehran_hot']:
   d=root/('Run'+row)
   for j in range(240):
    log=(d/'repair.log').read_text()
    if 'saved '+site in log or 'end' in log:break
    time.sleep(5)
   if (d/site/'rotor.def').exists():
    try:solve(row,site)
    except:traceback.print_exc()
   else:print('missing definition',row,site,flush=True)
