from pathlib import Path
import csv,re,json,math
def read(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(p,rows):
 with open(p,'w',newline='') as f:
  w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
def near(a,b,tol=1e-7):
 assert abs(float(a)-float(b))<tol,(a,b)
geo=read('results/geometry.csv');base=read('inputs/blade_thickness.csv')
assert len(geo)==len(base)==30
perf=read('results/performance_summary.csv')
assert len(perf)==4
allg=[];cases=[];summary=[]
for perfrow in perf:
 site=perfrow['point']
 cold=read('results/clearance_materials_'+site+'.csv')
 bcs=read('cfd/BC_'+site+'.csv')[1:]
 assert len(cold)==len(bcs)==30
 near(float(perfrow['air_kg_s'])+float(perfrow['fuel_kg_s']),perfrow['exhaust_kg_s'])
 near(float(bcs[-1]['Pt_out_Pa'])/float(read('cfd/BC_'+site+'.csv')[0]['Pt_in_Pa']),perfrow['PR'])
 for d,x,q,b in zip(geo,base,cold,bcs):
  assert d['row']==x['row']==q['row']==b['row']
  for k in ['hub_in','hub_out','tip_in','tip_out']:near(d[k],b['r_'+k+'_mm'])
  for k in ['tc_hub','tc_tip','tc_mid','cold_mm','count']:near(d[k],x[k])
  near(d['tc_mid'],(float(x['tc_hub'])+float(x['tc_tip']))/2)
  near(q['cold_mm'],x['cold_mm']);near(q['hot_mm'],b['hot_gap_mm'])
  near(float(q['cold_mm'])+float(q['casing_growth_mm'])-sum(float(q[k]) for k in ['disc_growth_mm','blade_thermal_mm','blade_centrifugal_mm']),q['hot_mm'])
  assert float(q['hot_mm'])>=0.5
  allg.append(dict(point=site,**q))
 best=min(cold,key=lambda x:float(x['hot_mm']))
 near(best['hot_mm'],perfrow['min_hot_gap_mm'])
 print(site,best['row'],best['hot_mm'])
 b=bcs[0]
 t=Path('reference/R1_source.ccl').read_text().replace('Coord 0.3','Coord 0.1')
 for field,key in [('Unit Vector Axial Component','dir_axial'),('Unit Vector Theta Component','dir_theta'),('Stationary Frame Total Temperature','Tt_in_K')]:
  t,n=re.subn(field+r' = [-.0-9]+',field+' = '+b[key],t);assert n==1
 vals=iter([b['Pt_in_Pa'],b['p_static_out_Pa']])
 t,n=re.subn(r'Relative Pressure = [0-9.]+',lambda m:'Relative Pressure = '+next(vals),t);assert n==2
 out=Path('cfd')/('R1_'+site);out.mkdir(exist_ok=True)
 (out/'setup.ccl').write_text(t)
 cases.append(dict(point=site,**b))
 # gap-only adjustment on fixed reference walls, not a thermal deformation field
 lines=['# +X axis, mm. gap-adjusted R1 on nominal walls, section point X Y Z']
 for line in Path('cfd/geometry/R1_sections.txt').read_text().splitlines()[1:]:
  g,j,x,y,z=map(float,line.split());r=math.hypot(y,z)
  delta=(float(geo[0]['cold_mm'])-float(b['hot_gap_mm']))*(g-1)/10
  l=1+delta/r
  lines.append(f'{int(g)} {int(j)} {x:.7f} {y*l:.7f} {z*l:.7f}')
 (out/'R1_gap_adjusted.txt').write_text('\n'.join(lines))
for i,x in enumerate(base):
 hot={q['point']:float(q['hot_mm']) for q in allg if q['row']==x['row']}
 summary.append(dict(row=x['row'],old_mm=x['cold_old_mm'],new_mm=x['cold_mm'],**hot,minimum_mm=min(hot.values()),worst=min(hot,key=hot.get)))
 for side in ['hub','tip']:
  if i:near(geo[i-1][side+'_out'],geo[i][side+'_in'])
 assert len(Path('cfd/geometry/'+x['row']+'_sections.txt').read_text().splitlines())==1079
save('results/all_clearances.csv',allg);save('results/clearance_summary.csv',summary);save('cfd/R1_cases.csv',cases)
print('minimum circumferential separation',min(float(x['adjacent_blade_mm']) for x in geo))
print('minimum axial envelope separation',min(float(x['previous_axial_mm']) for x in geo[1:]))
print('PASS 120 hot gaps, 30 geometry records, 4 mass/pressure balances')
