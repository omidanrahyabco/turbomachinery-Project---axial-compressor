import csv,pathlib
p=pathlib.Path('inputs/blade_thickness.csv')
a=list(csv.DictReader(open('../Final-4/inputs/blade_thickness.csv')))
tr={r['row']:r for r in csv.DictReader(open('../Final-4/Trial/results/test_geometry.csv'))}
for r in a:
 if r['row'] in tr:
  for k in ('tc_hub','tc_mid','tc_tip'):r[k]=tr[r['row']][k]
  r['model']=r['row']+'_trial'
with p.open('w',newline='') as f:
 w=csv.DictWriter(f,a[0]);w.writeheader();w.writerows(a)
