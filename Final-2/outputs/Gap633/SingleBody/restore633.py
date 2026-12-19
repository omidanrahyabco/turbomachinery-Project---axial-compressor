"""Python 3.9+. Join and verify all six archive pieces without overwriting existing models."""
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import hashlib,shutil,sys
here=Path(__file__).resolve().parent
dest=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here.parent
dest.mkdir(parents=True,exist_ok=True)
name='Locked633.stp'
target=dest/name
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for buf in iter(lambda:f.read(1024*1024),b''): h.update(buf)
    return h.hexdigest()
expected='0e44cd70a7279d8dae4511a2cc1c7259d0d4f5d1c06552f2d12b7a001a9c7fd1'
if target.exists():
    if sha(target)==expected: print('Already verified:',target);sys.exit(0)
    raise FileExistsError(target)
with TemporaryDirectory(dir=dest) as td:
    archive=Path(td)/'Locked633.zip'
    with archive.open('wb') as f:
        for i in range(1,7):
            with (here/f'Locked633.zip.{i:03d}').open('rb') as part:shutil.copyfileobj(part,f,1024*1024)
    with ZipFile(archive) as z:
        if z.namelist()!=[name] or z.getinfo(name).file_size!=780750707: raise ValueError('Incorrect archive')
        with z.open(name) as src,(Path(td)/name).open('wb') as dst:shutil.copyfileobj(src,dst,1024*1024)
    if sha(Path(td)/name)!=expected: raise ValueError('SHA-256 mismatch')
    with target.open('xb') as dst,(Path(td)/name).open('rb') as src:shutil.copyfileobj(src,dst,1024*1024)
print('Verified:',target,sha(target))
