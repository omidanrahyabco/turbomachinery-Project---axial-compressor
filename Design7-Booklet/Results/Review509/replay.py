"""Run with Python 3.12, NumPy, Cantera 3.2 from the audit folder or pass repository path as argv[1]. No project files are modified."""
import sys,csv,json,math
from pathlib import Path
o=Path(__file__).resolve().parent
repo=Path(sys.argv[1] if len(sys.argv)>1 else 'work/review').resolve()
u=repo/'Final-Organized-1/Final-4-Update'
d=u/'Design7';r=d/'results'
sys.path[:0]=[str(d/'meanline'),str(d/'inputs'),str(Path('work/checklib').resolve())]
import model as M
from gas import air
from site_conditions import SITES,derived
from thermomech import hot_clearances,Materials
def read(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(n,rows):
 with (o/(n+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
cal=json.loads((r/'calibration.json').read_text())
S=M.Settings(dev_offset=cal['dev_offset'])
rows=M.load_rows(span_scale=cal['span_scale'])
src=(d/'meanline/model.py').read_text()
# Only change the exit iteration cap. Retain the repository loss parameters and tolerance.
ns=M.__dict__.copy();exec(src[src.index('def run_row('):].replace('for outer in range(6):','for outer in range(60):'),ns)
audit=[];perf=[];cfx=[];points=[];mat=Materials()
for a in read(r/'performance_summary.csv'):
 name=a['point'];env=derived(SITES[name]);gas=air(env['x_vapour']);m=float(a['air_kg_s'])
 gap={b['row']:float(b['hot_mm'])/1000 for b in read(r/('clearance_materials_'+name+'.csv'))}
 def run(m,fun=M.run_compressor):
    return fun(gas,rows,m,env['T_K'],env['p_Pa'],3000,S,gap)
 c=run(m);alt=run(m,ns['run_compressor'])
 new,_=hot_clearances(rows,c['rows'],mat)
 old=read(r/('rows_'+name+'.csv'))
 for i,(b,z,row) in enumerate(zip(c['rows'],old,rows)):
    e=gas.h(b['Tt2'])-gas.h(b['Tt1'])-b['U']*(b['ct2']-b['ct1'])
    audit.append(dict(site=name,row=b['row'],Euler_residual_Jkg=e,mass_residual_kgs=b['rho1']*b['cx1']*row.area(True)*(1-row.blockage_in)-m,pt2_minus_saved_Pa=b['pt2']-float(z['pt2']),DH=b['DH'],DF=b['DF'],pt2_60_minus_6_Pa=alt['rows'][i]['pt2']-b['pt2']))
 worst=min(c['rows'][1:],key=lambda x:x['DH'])
 p=dict(site=name,PR_csv=a['PR'],PR_run=c['PR'],PR_60=alt['PR'],eta_is=c['eta_is'],power_MW=m*c['work']/1e6,max_gap_delta_mm=1000*max(abs(new[k]-gap[k]) for k in gap),minDH=worst['DH'],row=worst['row'],maxDF=max(b['DF'] for b in c['rows']),exit_angle_deg=math.degrees(math.atan2(c['rows'][-1]['ct2'],c['rows'][-1]['cx2'])))
 print(p);perf.append(p)
 for frac in [-.001,-.0005,0,.0001,.0003,.0005,.001]:
    try:
        z=run(m*(1+frac));v=z['PR'];msg='ok'
    except M.Choke as ex:v='';msg=str(ex)
    points.append(dict(site=name,delta_pct=frac*100,m=m*(1+frac),PR=v,status=msg))
 for b in read(u/'Results5/comparison.csv'):
    if b['case']!=name:continue
    key=b['row'];j=int(key[1:])*2-1
    raw=list(map(float,(u/('Run'+key)/name/'raw.csv').read_text().strip().split(',')))
    mi,mo,p1,t1,p2,t2,ps,vx,vy,vz,y,z=raw
    pr=p2/p1;eta=t1*(pr**(2/7)-1)/(t2-t1)
    flow=mi*int(read(r/'geometry.csv')[j-1]['count'])
    assert abs(flow-float(b['flow']))<1e-6
    assert abs(pr-float(b['PR']))<1e-7
    # Individual row replay with measured mass, absolute inlet totals and the prescribed inlet flow direction.
    rr=rows[j];ct=c['rows'][j]['ct1'];tan_a=ct/c['rows'][j]['cx1']
    def evaluate(v):
        return M.run_row(gas,rr,{},v,gas.h(t1),p1,ct,math.pi*100,S,gap[key])
    try:
        for _ in range(24):
            ht,pt,_,b2=evaluate(flow);ct=tan_a*b2['cx1']
        eff=(gas.h(gas.T_s0(gas.s0(t1)+gas.R*math.log(pt/p1)))-gas.h(t1))/(ht-gas.h(t1))
        val=[pt/p1,eff,100*(eta-eff),b2['p2']-ps]
    except M.Choke:val=['choke','','','']
    cfx.append(dict(row=key,site=name,flow=flow,imbalance_pct=100*abs(mi+mo)/mi,PR_CFX=pr,eta_gamma14=eta,eta_saved=b['eta'],eta_delta_pts_original=b['eta_diff_pts'],matched_PR=val[0],matched_eta=val[1],matched_delta_pts=val[2],pout_difference_Pa=val[3]))
print(cfx)
for n,x in [('row_audit',audit),('replay',perf),('CFX_check',cfx),('local_map',points)]:write(n,x)
print('max',*[max(abs(t[k]) for t in audit) for k in ['Euler_residual_Jkg','mass_residual_kgs','pt2_minus_saved_Pa']])
