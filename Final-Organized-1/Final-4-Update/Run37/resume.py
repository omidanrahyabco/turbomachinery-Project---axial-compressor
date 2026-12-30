from pathlib import Path as P
import os,subprocess as sp,sys,csv,time
bin=P(os.environ['AWP_ROOT242'])/'CFX/bin'
def post(n):
 sp.run([sys.executable,'post.py',n],check=True)
 script=P(n+'_field.cse')
 script.write_text(P('flow20.cse').read_text().replace('flow20.csv',n+'_field.csv'))
 with open(n+'_export.log','w') as out:sp.run([bin/'cfx5post.exe','-batch',script.name,n+'.res'],stdout=out,stderr=out,check=True)
 with open(n+'_shock.log','w') as out:sp.run([sys.executable,'shock.py',n+'_field'],check=True,stdout=out,stderr=out)
def test(n):
 if 'All target criteria reached' not in P(n+'.out').read_text(errors='ignore'):return False
 r=next(csv.DictReader(open(n+'.csv')))
 return float(r['mass_imbalance_pct'])<.1 and abs(float(r['Pt_in'])/101325-1)<.005 and 0<float(r['eta'])<1
if __name__=='__main__':
 last='r125_006'
 while P(last+'.dir').exists():time.sleep(10)
 time.sleep(3)
 post(last)
 if not test(last):sys.exit('hold: check 125 kPa')
 for k in (138,146):
  name='p'+str(k)
  cfg=P(name+'.ccl')
  s=P('stationary.ccl').read_text().replace('    BOUNDARY: INLET',f'''    BOUNDARY: OUTLET
      BOUNDARY CONDITIONS:
        MASS AND MOMENTUM:
          Relative Pressure = {k*1000} [Pa]
        END
      END
    END
    BOUNDARY: INLET''')
  cfg.write_text(s.replace('Factor = 0.6','Factor = 1.0'))
  import shutil
  if not P(name+'.def').exists():shutil.copyfile('r125.def',name+'.def')
  full=P(name+'_full.ccl')
  full.write_text(P('original.ccl').read_text().replace('Boundary Type = INLET','Boundary Type = INLET\n      Frame Type = Stationary').replace('125000.00 [Pa]',str(k*1000)+' [Pa]').replace('Timescale Factor = 1.0','Timescale Factor = 0.6'))
  sp.run([bin/'cfx5cmds.exe','-write','-def',name+'.def','-text',full.name],check=True)
  assert not P(name+'_001.out').exists()
  print('starting',name,time.ctime(),flush=True)
  with open(name+'.log','w') as out:sp.run([bin/'cfx5solve.exe','-def',name+'.def','-initial-file',last+'.res','-ccl',cfg.name,'-par-local','-partition','4','-batch'],stdout=out,stderr=out,check=True)
  last=name+'_001'
  post(last)
  if not test(last):sys.exit('hold: check '+name)

 sp.run([sys.executable,'compare.py'],check=True)
