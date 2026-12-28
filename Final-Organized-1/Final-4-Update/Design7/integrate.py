from pathlib import Path
import csv
src=Path('../Study37')
a=list(csv.DictReader(open(src/'inputs/blade_thickness.csv')))
t=next(csv.DictReader(open(src/'Trial/results/test_geometry.csv')))
for r in a:
 if r['row']==t['row']:
  for k in ['tc_hub','tc_tip','tc_mid']:r[k]=t[k]
  r['model']='R10_trial'
with open('inputs/blade_thickness.csv','w',newline='') as f:
 w=csv.DictWriter(f,a[0]);w.writeheader();w.writerows(a)
