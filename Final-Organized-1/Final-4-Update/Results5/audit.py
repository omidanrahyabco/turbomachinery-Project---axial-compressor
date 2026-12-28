from pathlib import Path as P
import json,re,csv,hashlib,math
D=P('Results5')
def read(p):return P(p).read_text(encoding='utf-8-sig',errors='replace')
def rows(p):return list(csv.DictReader(read(p).splitlines()))
def design(p):return rows('Design7/results/'+p+'.csv')
for name,n in [('geometry',30),('stage_trace',124),('all_clearances',120),('disc_screen',360),('matched',30),('map_limits',19)]:
 assert len(design(name))==n,name
assert min(float(r['hot_mm']) for r in design('all_clearances'))>.60
assert all(r['status']=='ok' for r in design('matched'))
assert len(rows(D/'work_trace.csv'))==124
assert len(rows(D/'test.csv'))==4 and all(abs(float(r['diff_MW']))<1e-7 for r in rows(D/'test.csv'))
a=rows(D/'comparison.csv')
checks=[];history=[]
for r in a:
 row=r['row'];site=r['case'];d=P('Run'+row)/site
 stem='case' if row=='R1' else 'rotor'
 bc=json.loads(read(d/'info.json'))['bc']
 ml=next(t for t in design('rows_'+site) if t['row']==row)
 c=read(d/('input.ccl' if row=='R1' else 'correct.ccl'))
 assert 'Interface Region List1 = PER1' in c and 'Interface Region List2 = PER2' in c
 assert 'Frame Type = Stationary' in c
 for key,k in [('Pt_in_Pa','pt1'),('Tt_in_K','Tt1'),('p_static_out_Pa','p2')]:
  assert str(bc[key]) in c and math.isclose(float(bc[key]),float(ml[k]),rel_tol=1e-7)
 assert math.isclose(float(bc['hot_gap_mm']),float(next(i['hot_mm'] for i in design('all_clearances') if i['point']==site and i['row']==row)),abs_tol=.001)
 log=read(d/(stem+'_001.out'))
 assert 'All target criteria reached' in log
 for it in log.split('OUTER LOOP ITERATION =')[1:]:
  eqs=dict(re.findall(r'\|\s*([UVW]-Mom|P-Mass|H-Energy|K-TurbKE|O-TurbFreq)\s*\|\s*[\d.]+\s*\|\s*([\d.E+-]+)',it))
  history.append(dict(row=row,site=site,iteration=int(it.split()[0]),**eqs))
 assert len(eqs)==7 and history[-1]['iteration']==int(r['iterations'])
 assert abs(float(r['PR'])-float(r['Pt_out'])/float(r['Pt_in']))<1e-8
 checks.append(dict(row=row,site=site,Pt_target=bc['Pt_in_Pa'],Pt_actual=r['Pt_in'],Tt_target=bc['Tt_in_K'],Tt_actual=r['Tt_in'],p_target=bc['p_static_out_Pa'],p_actual=r['p_out'],gap_mm=bc['hot_gap_mm'],iterations=r['iterations'],mass_diff_pct=r['imbalance'],**eqs))
for name,R in [('boundary_check',checks),('residuals',history)]:
 with open(D/(name+'.csv'),'w',newline='') as f:
  w=csv.DictWriter(f,R[0],extrasaction='raise');w.writeheader();w.writerows(R)
print('Checked',len(checks),'CFX points',len(history),'iterations')
if len(a)==4:
 assert len(rows(D/'shock.csv'))==36 and len(rows(D/'profiles.csv'))==4356
 assert len({(r['row'],r['case']) for r in a})==4
 for v in ('p138_001','p146_001','r125_006'):
  assert 'All target criteria reached' in read('Run37/'+v+'.out') and P('Run37/'+v+'.res').stat().st_size>1e8
 print('PASS 7 converged solutions, 36 shock scans, 4356 samples, 124 station pairs, 120 gaps, 360 disk scenarios, 30 sensitivities')

