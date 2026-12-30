"""Python 3.11+ | Run from a full checkout, in a folder with 6 GB free."""
import csv,hashlib,zipfile,tempfile,shutil,sys
from pathlib import Path
from contextlib import ExitStack
here=Path(__file__).resolve().parent
base=here.parent
target=Path(sys.argv[1] if len(sys.argv)>1 else 'M701JAC-Final.zip')
def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
table=read(here/'manifest.csv')
assert len(table)==1628 and len(set(t['path'] for t in table))==1628
with ExitStack() as stack:
 tmp=Path(stack.enter_context(tempfile.TemporaryDirectory(dir=target.parent)))
 sources={}
 for folder in sorted(set(v['archive'] for v in table if v['archive'])):
  d=base/folder
  path=tmp/(d.name+'.zip')
  with path.open('xb') as out:
   for v in read(d/'parts.csv'):
    p=d/v['part']
    if digest(p)!=v['sha256']:raise ValueError(p)
    with p.open('rb') as part:shutil.copyfileobj(part,out)
  sources[folder]=stack.enter_context(zipfile.ZipFile(path))
  print('Verified',folder,flush=True)
 with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=1) as out:
  for r in table:
   n=r['source'];a=r['archive']
   with (sources[a].open(n) if a else (base/n).open('rb')) as src:
    v=zipfile.ZipInfo(r['path'],tuple(map(int,r['timestamp'].split())))
    v.external_attr=int(r['attributes']);v.create_system=0
    v.compress_type=zipfile.ZIP_DEFLATED;v._compresslevel=1
    h=hashlib.sha256()
    with out.open(v,'w') as f:
     while chunk:=src.read(1024*1024):
      h.update(chunk);f.write(chunk)
    if h.hexdigest()!=r['sha256'] or v.file_size!=int(r['bytes']):raise ValueError(r['path'])
print('All files verified:',len(table),flush=True)
sha=digest(target)
print('SHA256',sha)
if sha!=(here/'M701JAC-Final.sha256').read_text().split()[0]:
 print('ZIP encoding differs. Checking extracted contents.')
 with zipfile.ZipFile(target) as z:
  for r in table:
   with z.open(r['path']) as f:
    if hashlib.file_digest(f,'sha256').hexdigest()!=r['sha256']:raise ValueError(r['path'])
else:print('Identical ZIP')

