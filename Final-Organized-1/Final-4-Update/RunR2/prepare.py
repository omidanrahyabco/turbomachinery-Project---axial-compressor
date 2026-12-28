from pathlib import Path as P
base=P('RunR2').resolve()
s=P('Run37/Rotor37/mesh_script.py').read_text()
s=s[:s.index('    # length')]+'''    say(str([(f.Id,f.Centroid[0],f.Area) for f in faces]))
    assert len(faces)==15
    scale=1000 if max(f.Area for f in faces)<1 else 1
    sel={k:[] for k in ('HUB','SHROUD','PER1','PER2','INLET','OUTLET','BLADE')}
    for f in faces:
        x,y,z=[v*scale for v in f.Centroid];r=math.hypot(y,z);a=f.Area*scale**2
        if x<550:n='INLET'
        elif x>805:n='OUTLET'
        elif a>140000:n='PER1' if z<0 else 'PER2'
        elif r<910:n='HUB'
        elif r>1240 and a>5000:n='SHROUD'
        else:n='BLADE'
        sel[n].append(f)
    say(str({n:[f.Id for f in v] for n,v in sel.items()}))
    assert [len(sel[n]) for n in ['HUB','SHROUD','BLADE','PER1','PER2','INLET','OUTLET']]==[4,3,4,1,1,1,1]
'''+s[s.index('    ns = {}'):]
s=s.replace('3.0, 1.1, 0.02, 4','13.0, 4.2, 0.02, 4').replace('Rotor37','R1')
for name in ('iso','tehran_hot'):
 d=base/name
 (d/'mesh.py').write_text(s)
 c=P('Design7/cfd/R1_'+name+'/setup.ccl').read_text().replace('Boundary Type = INLET','Boundary Type = INLET\n      Frame Type = Stationary').replace('R1_iso','R1'+name.replace('_','')).replace('Timescale Factor = 1.0','Timescale Factor = 0.55')
 import json,re
 b=json.load(open(d/'info.json'))['bc']
 for key,fld in [('dir_axial','Unit Vector Axial Component'),('dir_theta','Unit Vector Theta Component'),('Tt_in_K','Stationary Frame Total Temperature')]:
  c=re.sub(fld+' = [-.0-9]+',fld+' = '+b[key],c)
 vals=iter([b['Pt_in_Pa'],b['p_static_out_Pa']])
 c=re.sub('Relative Pressure = [0-9.]+',lambda m:'Relative Pressure = '+next(vals),c)
 (d/'input.ccl').write_text(c.replace('DOMAIN: R1','DOMAIN: R2'))
t=P('Run37/rotor37.wbjn').read_text()
t=t[t.index('for case in cases:'):t.index('        for r in [x')].replace('cases:',"['iso','tehran_hot']:").replace('mesh_script.py','mesh.py').replace('passage.json','info.json')
q='''SetScriptVersion(Version="24.2")
import os,traceback
BASE=r"'''+str(base)+'''"
f=open(BASE+"/journal.log","a")
def say(x):
 f.write(str(x)+"\\n");f.flush()
'''+t.replace('        say("===','        Reset()\n        say("===')+'''        setup=s.GetContainer(ComponentName="Setup")
        setup.Edit(Interactive=False)
        setup.SendCommand(Command=open(d+'/input.ccl').read())
        setup.SendCommand(Command=">writeCaseFile filename="+d.replace(chr(92),"/")+"/case.def,operation=write def file")
        setup.Exit()
        Save(FilePath=d+"/R2.wbpj",Overwrite=True)
        say("saved "+case)
    except:
        say(traceback.format_exc())
        for msg in GetMessages():say(msg.Summary)
say("end")
'''
(base/'launch.wbjn').write_text(q)
