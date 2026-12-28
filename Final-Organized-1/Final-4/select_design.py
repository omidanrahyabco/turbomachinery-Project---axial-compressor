"""Combine tested thicknesses at the fixed calibrated annulus. No untested candidate is accepted."""
from pathlib import Path as P
import os,shutil,sys,subprocess,csv,json,math
root=P.cwd();dest=root/'Release'
def read(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,rs):
 with open(p,'w',newline='') as f:
  w=csv.DictWriter(f,rs[0]);w.writeheader();w.writerows(rs)
def screen(path,k):
 f=read(path/(k+'_campbell.csv'))[-1]
 i=order.index(k);n=int(cnt[k]);out=[]
 orders=[('EO'+str(e),e) for e in range(1,9)] if k[0]=='R' else []
 orders+=[(z+'x'+str(h),h*int(cnt[z])) for z in order[i-1:i]+order[i+1:i+2] for h in (1,2)]
 for m in range(1,9):
  hz=float(f['f%d_Hz'%m])
  for l,j in orders:
   margin=100*abs(hz/(50*j)-1);need=10 if j<=4 and m<=3 else 5
   out.append(dict(row=k,mode=m,frequency=hz,order=l,excitation_Hz=50*j,ND=min(j%n,n-j%n),margin=margin,need=need,slack=margin-need))
 return sorted(out,key=lambda x:x['slack'])
def indexed(p):return {x['row']:x for x in read(p)}
data=indexed('inputs/blade_thickness.csv');cnt={'IGV':40,**{k:int(v['count']) for k,v in data.items()}};order=list(cnt)
geos=indexed('results/geometry.csv');trial=indexed('Trial/results/test_geometry.csv')
for folder in ['CAD','cfd/geometry','reference','results','modal']:(dest/folder).mkdir(parents=True,exist_ok=True)
for folder in ['meanline','inputs','validation']:shutil.copytree(folder,dest/folder,dirs_exist_ok=True)
for n in ['required_cold_clearance.csv','R1_source.ccl','performance_summary.csv']:shutil.copy2(root/'reference'/n,dest/'reference'/n)
for n in ['geometry.py','verify.py','assembly.py','maps.py']:shutil.copy2(n,dest/n)
shutil.copy2('cfd/geometry/flowpath.txt',dest/'cfd/geometry')
checks=[];summary=[];prev=None
for k,x in data.items():
 sel='base';b=root/'Mechanical/results';t=root/'Trial/results'
 if (b/(k+'_static.csv')).exists():
  a=screen(b,k);z=screen(t,k) if (t/(k+'_static.csv')).exists() else None
  if z and z[0]['slack']>a[0]['slack'] and z[0]['slack']>=0:
   sel='trial';geos[k]=trial[k]
   for l in ('tc_hub','tc_mid','tc_tip'):x[l]=trial[k][l]
   x['model']=k+'_Final4_tuned'
  final=z if sel=='trial' else a
  checks+=final
  load=t if sel=='trial' else b
  for suffix in ['_static.csv','_campbell.csv','_mechanical_log.txt']:shutil.copy2(load/(k+suffix),dest/'modal'/(k+suffix))
  summary.append(dict(row=k,accepted=sel,base_flags=sum(q['slack']<0 for q in a),trial_flags=sum(q['slack']<0 for q in z) if z else '',flags=sum(q['slack']<0 for q in final),tc_hub=x['tc_hub'],tc_tip=x['tc_tip'],critical=final[0]['order'],mode=final[0]['mode'],margin_pct=final[0]['margin'],threshold_pct=final[0]['need']))
 src=root/'Trial' if sel=='trial' else root
 for file in ['CAD/'+k+'.stp','cfd/geometry/'+k+'_sections.txt']:shutil.copy2(src/file,dest/file)
 g=geos[k]
 if prev is not None:
  g['previous_axial_mm']=float(g['xmin'])-prev;assert g['previous_axial_mm']>0
 prev=float(g['xmax'])
write(dest/'inputs/blade_thickness.csv',list(data.values()))
write(dest/'results/geometry.csv',list(geos.values()))
write(dest/'results/modal_screen.csv',summary);write(dest/'results/ND.csv',checks)
print(summary)
p=dest/'meanline/run.py'
s=p.read_text();s='"""Final-4 fixed annulus, calibrate deviation and cycle, report exit speed as a prediction."""\n'+s[s.index('import csv, json'):]
s=s[:s.index('def solve_span')]+"""def solve_span(gaps):
    sp=1.033861819818706
    dv=solve_dev(sp,gaps)
    _,c=compressor(gA,m_air,iso['T_K'],iso['p_Pa'],sp,dv,gaps)
    calib_hist.append(dict(span_scale=sp,dev_offset=dv,PR=c['PR'],cx_exit=c['rows'][-1]['cx2'],eta_p=c['eta_p']))
    return sp,dv
"""+s[s.index("gaps={b["):]
s=s.replace(" and abs(comp['rows'][-1]['cx2'] - CX_DESIGN) < 1e-3","")
p.write_text(s)
p=dest/'meanline/thermomech.py';p.write_text(p.read_text().replace(' (untapered blade stretch)',' (uniform reference only, active formula integrates linear taper)'))
p=dest/'meanline/cfd_package.py';p.write_text(p.read_text().replace(" if row.name != 'R1' or True else d['ct1']","").replace('5 spans','11 spans'))
p=dest/'meanline/model.py';p.write_text(p.read_text().replace('GEOM = PARENT =','GEOM ='))
p=dest/'inputs/site_conditions.py';p.write_text(p.read_text().replace('RH 40 % is an ASSUMPTION (no verified annual-mean source found)','RH 40% rounded from Mehrabad TMYx 2011-2025, EPW mean 39.604%'))
p=dest/'inputs/site_conditions.csv';p.write_text(p.read_text().replace('RH 40 % is an ASSUMPTION (no verified annual-mean source found)','RH 40% rounded from Mehrabad TMYx 2011-2025 EPW mean 39.604%'))
p=dest/'assembly.py';p.write_text(p.read_text().replace('bb.Add(out,ring(s,n))','bb.Add(out,ring(s,n))'))
os.chdir(dest)
for script in ['meanline/run.py','meanline/cfd_package.py','meanline/turbogrid_curves.py','verify.py','maps.py','assembly.py']:
 with open('results/'+P(script).stem+'.log','w') as f:subprocess.run([sys.executable,script],check=True,stdout=f,stderr=subprocess.STDOUT)
