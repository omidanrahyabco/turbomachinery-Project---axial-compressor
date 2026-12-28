import subprocess as s,sys
from pathlib import Path
Path('CAD').mkdir(exist_ok=True)
for name in ['integrate','meanline/run','meanline/cfd_package','meanline/turbogrid_curves','study','maps','benchmark','geometry','verify','matched']:
 print(name,flush=True)
 with open(Path(name).name+'.log','w') as f:
  v=s.run([sys.executable,name+'.py'],stdout=f,stderr=s.STDOUT)
  if v.returncode:print('FAILED',name,flush=True)
