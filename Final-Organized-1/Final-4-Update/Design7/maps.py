import csv,sys,json,math
sys.path[:0]=['meanline','inputs']
from site_conditions import SITES,derived
from gas import air
import model as M
from thermomech import Materials,hot_clearances
def read(p):
 with open(p) as f:return list(csv.DictReader(f))
def save(p,x):
 with open('results/'+p+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,x[0]);w.writeheader();w.writerows(x)
cal=json.load(open('results/calibration.json'));rows=M.load_rows(span_scale=cal['span_scale']);S=M.Settings(dev_offset=cal['dev_offset'])
curves=[];limits=[];options=[];mat=Materials()
for pt in read('results/performance_summary.csv'):
 name=pt['point'];d=derived(SITES[name]);gas=air(d['x_vapour']);m0=float(pt['air_kg_s'])
 gaps={q['row']:float(q['hot_mm'])/1000 for q in read('results/clearance_materials_'+name+'.csv')}
 def solve(m,rpm,g):
  return M.run_compressor(gas,rows,m,d['T_K'],d['p_Pa'],rpm,S,g)
 for speed in [3000,2850,2700,2550,3150]:
  def sample(m):
   try:c=solve(m,speed,gaps)
   except (M.Choke,ValueError,OverflowError,ZeroDivisionError):return None
   if not (1<c['PR']<120 and 0<c['eta_is']<1):return None
   a=c['rows'][1:];peak=max(a,key=lambda x:x['DF'])
   return dict(point=name,rpm=speed,mdot=m,corrected_mdot=m*math.sqrt(d['T_K']/288.15)/(d['p_Pa']/101325),PR=c['PR'],eta_is=c['eta_is'],max_DF=peak['DF'],row=peak['row'],min_DH=min(x['DH'] for x in a),min_flux_margin=min(x['mflux_margin'] for x in a))
  center=m0*speed/3000
  lo=center*.60;hi=center*1.20
  # Find a physically usable seed from just below choke.
  def chokes(m):
   try:solve(m,speed,gaps);return False
   except M.Choke:return True
  if chokes(lo) or not chokes(hi):
   print('unbracketed',name,speed,flush=True);continue
  for _ in range(23):
   mid=(lo+hi)/2
   if chokes(mid):hi=mid
   else:lo=mid
  grid=[lo*(1-fr) for fr in [0.00001,.00003,.00005,.0001,.0002,.0003,.0004,.0005,.0007,.001,.0015,.002,.003,.005,.008,.012,.02,.04,.08]]
  if speed==3000:grid.append(m0)
  samples=[x for m in sorted(set(grid)) if (x:=sample(m))]
  ok=[x for x in samples if x['max_DF']<.60]
  if not ok:continue
  low=min(ok,key=lambda x:x['mdot'])['mdot']
  prior=[x['mdot'] for x in samples if x['mdot']<low and x['max_DF']>=.60]
  edge=None
  if prior:
   a=max(prior)
   for _ in range(14):
    m=(a+low)/2
    x=sample(m)
    if x is None or x['max_DF']>=.60:a=m
    else:low=m
   edge=sample(low);ok.append(edge)
  label='model choke'
  curves+=sorted(ok,key=lambda x:x['mdot'])
  op=sample(m0) if speed==3000 else max(ok,key=lambda x:x['eta_is'])
  margin=100*(op['mdot']-edge['mdot'])/op['mdot'] if edge and speed==3000 else ''
  limits.append(dict(point=name,rpm=speed,highest_flow=lo,limit=label,reference_flow=op['mdot'],DF06_flow=edge['mdot'] if edge else '',flow_margin_to_DF06_pct=margin,measured_surge='unknown'))
  print(name,speed,round(lo,2),label,margin,flush=True)
 save('speedlines',curves);save('map_limits',limits)
 for material,restore in [('IN718',False),('12CrDisk',True),('12CrDisk',False),('IN718',True)]:
  rows=M.load_rows(span_scale=cal['span_scale'])
  for i in (13,14,15):mat.assign['Disc'+str(i)]=material
  if restore:
   for x,b in zip(rows[1:],M._read(M.GEOM)):
    if int(x.name[1:])>=13:x.clearance_cold=float(b['cold_old_mm'])/1000
  g=gaps.copy();status='ok';c=None
  for i in range(25):
   try:c=solve(m0,3000,g)
   except M.Choke:status='choked';break
   gg,rec=hot_clearances(rows,c['rows'],mat)
   if min(gg.values())<=0:status='interference';break
   if max(abs(g[k]-gg[k]) for k in g)<1e-6:break
   g={k:.5*(gg[k]+g[k]) for k in g}
  else:status='not converged'
  options.append(dict(point=name,disc=material,rear_gaps='original' if restore else 'updated',status=status,min_rear_mm=1000*min(gg[r.name] for r in rows[-6:]) if status!='choked' else '',eta_p=c['eta_p'] if status=='ok' else '',PR=c['PR'] if status=='ok' else '',temperature_limit_C=mat.tmax(material),max_rear_disc_C=max(q['T_disc_C'] for q in rec[-6:]) if status!='choked' else ''))
  rows=M.load_rows(span_scale=cal['span_scale'])
 save('disc_sensitivity',options)
