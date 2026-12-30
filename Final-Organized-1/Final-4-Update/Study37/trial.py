from geometry import *
import shutil,os,subprocess,time
root=Path.cwd()
dest=root/'Trial';dest.mkdir(exist_ok=True)
for path in ['CAD','cfd/geometry','inputs','results','scripts']:(dest/path).mkdir(exist_ok=True,parents=True)
for f in ['inputs/blade_properties.csv','scripts/mech_blade.py']:shutil.copy2(root/'Mechanical'/f,dest/f)
s=(root/'Mechanical/design.wbjn').read_text().replace(str(root/'Mechanical'),str(dest)).replace('"..", "CAD"','"CAD"')
s=s.replace('for name in rows:',"""import time
for name in rows:
    marker=os.path.join(BASE,'CAD',name+'.ready')
    for wait in range(600):
        if os.path.exists(marker): break
        time.sleep(2)
    if not os.path.exists(marker): break
    if open(marker).read().strip()!='solve':continue""")
(dest/'design.wbjn').write_text(s,encoding='ascii')
shutil.copy2(root/'Mechanical/inputs/rows_to_run.txt',dest/'inputs/rows_to_run.txt')
scale=json.load(open('results/calibration.json'))['span_scale']
rows={r.name:r for r in M.load_rows(span_scale=scale)}
trial=[]
for k in (dest/'inputs/rows_to_run.txt').read_text().split():
 for tick in range(240):
  if (root/('Mechanical/results/'+k+'_static.csv')).exists():break
  time.sleep(5)
 else:break
 subprocess.run([sys.executable,'tuning.py'],check=True,stdout=subprocess.DEVNULL)
 mods={x['row']:x for x in M._read('results/tuning_candidates.csv')}
 status='skip'
 if k in mods:
  x=mods[k];r=rows[k];r.tc_hub=float(x['hub']);r.tc_tip=float(x['tip']);r.tc=(r.tc_hub+r.tc_tip)/2
  os.chdir(dest)
  for ext in ([.15,.32,.23] if k=='S11' else [.2,.28,.15]):
   try:sh,d=build(r,ext);status='solve';trial.append(d);save('results/test_geometry.csv',trial);break
   except Exception as e: print(k,repr(e),flush=True)
  os.chdir(root)
 (dest/('CAD/'+k+'.ready')).write_text(status)
 print(k,status,flush=True)
