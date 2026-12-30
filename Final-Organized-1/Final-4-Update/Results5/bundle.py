from pathlib import Path as P
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,sys,time
z=P('M701JAC-Final.zip')
def files(root):
 for p in sorted(P(root).rglob('*')):
  if not p.is_file() or '__pycache__' in p.parts or p.suffix in ('.lock','.pyc','.tmp') or any(x.endswith('.dir') for x in p.parts):continue
  if root=='Run37' and (p.suffix=='.res' and p.stem not in ('r125_006','p138_001','p146_001','inlet_001','inlet_002') or p.parts[1] in ('m20_001','M701JAC_CFD_files')):continue
  if root=='RunR2' and len(p.parts)==3 and p.name in ('R2.wbpj','case.def','input.ccl') or root=='RunR2' and len(p.parts)>3 and p.parts[2]=='R2_files':continue
  if root=='Results5' and p.name in ('bundle.log','bundle.err','ready','retry.err','errors.log','solver.log'):continue
  yield p
with ZipFile(z,'x' if len(sys.argv)==1 else 'a',ZIP_DEFLATED,compresslevel=1) as out:
 roots=['Design7','Study37','Final-4/Mechanical','Final-4/Trial','Final-4/results','Final-4/inputs','Run37','RunR1'] if len(sys.argv)==1 else ['RunR2','Results5']
 for root in roots:
  print(root,flush=True)
  for p in files(root):out.write(p)
 if len(sys.argv)>1:
  out.writestr('START.txt','برای مطالعه از Results5/Report.pdf شروع کنید. برای پیوند فایل‌ها Results5/Report.html و برای راهنمای اجرا Results5/README.md را ببینید. این بسته شامل نتایج نهایی و ورودی‌های مرتبط است. کتابخانه‌ها، کش و خروجی حجیم حل‌های ناموفق حذف شده‌اند. برای R2 از Fixed و rotor.def استفاده کنید. اجرای اسکریپت‌های اولیه روی فایل‌های اصلی توصیه نمی‌شود.'.encode('utf-8-sig'))
  out.writestr('index.csv','path,bytes,CRC32\n'+''.join(f'"{v.filename}",{v.file_size},{v.CRC:08x}\n' for v in out.infolist()))
print('closed',z.stat().st_size,flush=True)
if len(sys.argv)>1:
 with ZipFile(z) as f:
  assert len(set(f.namelist()))==len(f.namelist())
  assert f.testzip() is None
  print(len(f.namelist()),'CRC OK')
 with z.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 z.with_suffix('.sha256').write_text(sha+'  '+z.name)
 print(sha)

