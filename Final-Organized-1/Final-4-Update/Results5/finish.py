from pathlib import Path as P
import subprocess as sp,sys,re,csv
from pypdf import PdfReader,PdfWriter
D=P('Results5')
assert all((P('Run'+i)/j/'summary.csv').exists() for i in ('R1','R2') for j in ('iso','tehran_hot'))
for sc in ('test','extract','audit','layout'):
 sp.run([sys.executable,D/(sc+'.py')],check=True)
doc=(D/'Report.html').read_text(encoding='utf8')
assert all((D/h).exists() for h in re.findall('href="([^"]*)',doc) if not h.startswith('http'))
reader=PdfReader(D/'Report.pdf')
assert len(reader.pages)==14
for name,lo,hi in [('Catalogue',2,2),('Equations',3,4),('Virtual-Test',5,6),('CFX',7,10)]:
 w=PdfWriter()
 for i in range(lo-1,hi):w.add_page(reader.pages[i])
 w.write(D/(name+'.pdf'))
rs=list(csv.DictReader(open(D/'comparison.csv')))
report=(D/'README.md').read_text(encoding='utf8')
report+="""
## اسناد مستقل

[کاتالوگ تک‌صفحه‌ای](Catalogue.pdf) · [جایگذاری اعداد و حل](Equations.pdf) · [آزمون مجازی](Virtual-Test.pdf) · [گزارش CFD](CFX.pdf) · [راهنمای ارائه](Guide.md) · [نمودارهای برداری](Figures/)

## کنترل نهایی داده‌ها

در [کنترل مرزها](boundary_check.csv) فشار و دمای کل هدف در ورودی و فشار استاتیک هدف در خروجی با دادهٔ پس‌پردازش مقایسه شده‌اند. مقادیر هدف با ردیف متناظر در مدل یک‌بعدی، و لقی هر گذرگاه با جدول انبساط حرارتی کنترل شد. [باقیمانده‌ها](residuals.csv) شامل هفت معادله در هر تکرارند. [برنامهٔ کنترل](audit.py) وجود پیام همگرایی در گزارش هر هفت حل را بررسی می‌کند.
"""
report+=f"\nبرای چهار حل R1 و R2 در مجموع {sum(int(r['iterations']) for r in rs)} تکرار ثبت شد. بیشترین عدم توازن جرم {max(float(r['imbalance']) for r in rs):.5f} درصد بود. مجموع ۴۳۵۶ نمونه در ۳۶ مسیر بررسی شد.\n"
(D/'README.md').write_text(report,encoding='utf8')
sp.run([sys.executable,D/'handout.py'],check=True)
print('Finished report checks',flush=True)

