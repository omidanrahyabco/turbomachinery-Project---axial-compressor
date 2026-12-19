from pathlib import Path
import zipfile,sys
out=Path('outputs');c=out/'CAD'
def pack(name,files):
    path=out/(name+'.zip')
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as f:
        for i in files:
            assert i.stat().st_size>0
            f.write(i,i.relative_to(c) if c in i.parents else i.name)
    with zipfile.ZipFile(path) as f:assert f.testzip() is None
    print(name,len(files),path.stat().st_size)
common=[c/'ANSYS_FA.html',c/'zones.csv',c/'BC_reference.csv',c/'verification.csv']
if 'native' in sys.argv:
    native=[p for p in (c/'Native').glob('*') if p.name.startswith('M701') and p.suffix.lower() in ['.sldprt','.sldasm']]
    assert len(native)==33
    pack('SolidWorks-15',native+common)
else:
    pack('Fluent-15',common+list((c/'Fluid').glob('*.stp'))+list((c/'Stage').glob('Air*.stp'))+[c/'Air360.stp'])
    pack('Mechanical-15',common+list((c/'Blades').glob('*.stp'))+list((c/'Stage').glob('Stage*.stp'))+[c/(name+'.stp') for name in ['FullAssembly','FullRotorStator','Hub','Casing','Meridian']])
    pack('CAD-source',common+[out/i for i in ['build_cad.py','conditions.py','verify_step.py','air360.py','blade_rows.csv']])
