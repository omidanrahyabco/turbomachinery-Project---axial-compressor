from pathlib import Path as P
import csv
def read(p):
 with open(p,encoding='utf-8-sig') as f:return {x['row']:x for x in csv.DictReader(f)}
ref=read('reference/blade_properties.csv')
d=read('results/clearance_materials_tehran_hot.csv')
rows=[]
for k,x in d.items():
 v=ref[k];v['T_blade_design_C']=x['T_blade_C'];v['E_Pa']=float(x['E_blade_GPa'])*1e9;v['yield_MPa']=x['yield_blade_MPa'];rows.append(v)
with open('Mechanical/inputs/blade_properties.csv','w',newline='') as f:
 w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
P('Mechanical/inputs/rows_to_run.txt').write_text('R1\nR2\nR3\nR5\nR7\nR8\nR10\nS11\n')
