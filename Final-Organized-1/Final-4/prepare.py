import csv,math
from pathlib import Path
def read(name):
 with open('reference/'+name,encoding='utf-8-sig') as f:return {x['row']:x for x in csv.DictReader(f)}
br=read('blade_rows.csv');z=read('CAD/zones.csv');xc=read('Gap633/zones.csv');at=read('Gap633/Attachments.csv')
s=read('final_design_summary.csv');g=read('required_cold_clearance.csv');bc=read('BC_iso.csv');d=read('rows_iso.csv')
v={x['name']:(float(x['tc_hub']),float(x['tc_tip'])) for n in ('variants.csv','variants2.csv') for x in csv.DictReader(open('reference/'+n))}
v['R1_t110_045']=(.110,.045)
assert len(br)==30 and br.keys()==s.keys()==z.keys()==xc.keys()==at.keys()==g.keys()
data=[]
for k,b in br.items():
 name=s[k]['model'];h,t=v[name] if name!=k else (.1,.1)
 cold=float(at[k]['tip_clearance_radial_mm'])
 assert abs(cold-float(g[k]['cold_build_mm']))<1e-6
 assert int(b['count'])==int(bc[k]['blades'])==int(xc[k]['count'])
 for side,j in [('in',1),('out',2)]:
  assert abs(float(b['metal_'+side+'_deg'])*(-1 if k[0]=='R' else 1)-float(d[k]['kappa'+str(j)]))<1e-5
  for wall in ['hub','tip']:
   key=wall+'_'+side
   assert abs(1080.92795+1.0316436933247135*(float(z[k][key])-1080.92795)-float(bc[k]['r_'+key+'_mm']))<1e-5
 # 0.50 mm project target plus 0.10 mm numerical design allowance, round up to 0.01 mm
 gap=max(cold,math.ceil(100*(float(g[k]['max_closure_mm'])+.60)-1e-8)/100)
 data.append(dict(row=k,model=name,tc_hub=h,tc_tip=t,tc_mid=(h+t)/2,cold_old_mm=cold,cold_mm=gap,x_center_mm=xc[k]['x_center_mm'],**{j:b[j] for j in ['metal_in_deg','metal_out_deg','stagger_deg','count','chord_mm','axial_chord_mm']},**{'base_'+j:z[k][j] for j in ['hub_in','hub_out','tip_in','tip_out']}))
with open('inputs/blade_thickness.csv','w',newline='') as f:
 w=csv.DictWriter(f,data[0]);w.writeheader();w.writerows(data)
print('Verified all rows, revised gaps',sum(x['cold_mm']>x['cold_old_mm'] for x in data))
