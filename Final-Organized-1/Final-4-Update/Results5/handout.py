from pathlib import Path as P
import csv,re,zipfile,html,xml.etree.ElementTree as ET
D=P('Results5');G=D/'Figures';G.mkdir(exist_ok=True)
def data(n):return list(csv.DictReader(open(n,encoding='utf-8-sig')))
doc=(D/'Report.html').read_text(encoding='utf8')
graphs=re.findall(r'<svg .*?</svg>',doc,re.S)
assert len(graphs)==4
for k,s in zip(['01-Mach','02-Pressure','03-ISO-map','04-Tehran-map'],graphs):
 s=s.replace('<svg ','<svg width="1360" height="570" ').replace('style="font:13px Arial"','font-family="Arial" font-size="13"')
 ET.fromstring(s)
 (G/(k+'.svg')).write_text(s,encoding='utf8')
a=data(D/'comparison.csv')
def bars(key,unit,scale,title,name):
 w=900
 g=f'<svg xmlns="http://www.w3.org/2000/svg" width="1350" height="630" viewBox="0 0 900 420" font-family="Arial" font-size="20" fill="#15364a"><rect width="900" height="420" fill="white"/><text x="30" y="40" font-weight="bold" font-size="24">{title}</text>'
 limit=max(float(r['ML_'+key])*scale for r in a)*1.1
 for j,r in enumerate(a):
  y=70+78*j
  g+=f'<text x="30" y="{y+29}">{r["row"]}  {("ISO" if r["case"]=="iso" else "Tehran hot")}</text>'
  for i,(prefix,col) in enumerate([('ML_','#778da6'),('','#08796e')]):
   v=float(r[prefix+key])*scale;ln=v/limit*570;h=y+28*i
   g+=f'<rect x="200" y="{h}" width="{ln}" height="21" fill="{col}"/><text x="{210+ln}" y="{h+17}">{v:.3f}{unit}</text>'
 g+='<text x="200" y="400" fill="#778da6">Meanline</text><text x="350" y="400" fill="#08796e">CFX</text></svg>'
 ET.fromstring(g)
 (G/name).write_text(g,encoding='utf8')
bars('eta','%',100,'Total-to-total isentropic efficiency','05-Efficiency.svg')
bars('PR','',1,'Rotor total pressure ratio','06-PR.svg')
bars('flow','',1,'Mass flow (kg/s)','07-Flow.svg')
bars('angle','°',1,'Absolute exit flow angle','08-Angle.svg')
def csvtable(source,cols):
 l=data(source)
 return '| '+' | '.join(cols)+' |\n|'+'---|'*len(cols)+'\n'+''.join('| '+' | '.join(str(round(float(r[k]),4)) if k!='point' else r[k] for k in cols)+' |\n' for r in l)
txt="""# راهنمای انتقال به گزارش و اسلاید

گزارش ۱۴ صفحه‌ای را از Report.pdf بخوانید. نسخهٔ HTML برای کپی متن و جدول‌هاست. برای پیوند به تمام مدل‌ها از نسخهٔ کامل پروژه استفاده کنید. از پوشهٔ Figures نمودارهای برداری را مستقیم در Word و PowerPoint درج کنید. واحدها در تصویر یا جدول آمده‌اند. اعداد زیر گرد شده‌اند.

## عملکرد سیکل و کمپرسور

"""+csvtable('Design7/results/performance_summary.csv',['point','air_kg_s','PR','eta_is','W_comp_MW','P_MW','T_exhaust_C','min_hot_gap_mm'])+"""
ستون eta_is کسر بازده ایزنتروپیک کمپرسور است. W_comp_MW توان مصرفی کمپرسور و P_MW توان خروجی خالص مدل است. اختلاف توان ۴۸۴ کیلوواتی با کاتالوگ به اجرای ضرایب قبلی مربوط است. ستون ISO این جدول پس از تنظیم مجدد است.

## راهنمای شکل‌ها

| شماره | موضوع | منبع |
|---|---|---|
| ۰۱ و ۰۲ | ماخ نسبی و فشار استاتیک روی مسیر ۹۰٪ ارتفاع، وسط گام | profiles.csv و shock.csv |
| ۰۳ و ۰۴ | نسبت فشار برحسب دبی واقعی در دورهای مختلف | speedlines.csv و map_limits.csv |
| ۰۵ تا ۰۸ | بازده، نسبت فشار، دبی و زاویهٔ خروج روتور | comparison.csv |

## نکاتی که باید در دفاع گفته شوند

۱. تنظیم دوبارهٔ ضرایب باعث بازتولید اهداف ISO شد. اعتبارسنجی جداگانه بر داده‌های NASA تکیه دارد و هنوز خطای بازده دیده می‌شود.

۲. همگرایی عددی در شبکهٔ فعلی بررسی شده است. استقلال از شبکه و مقایسه در دبی برابر همچنان ضروری‌اند.

۳. فاصله تا معیار DF شاخص مدل است. حد واقعی سرج از این محاسبات به دست نمی‌آید.

۴. تخمین چرخه‌های دیسک دوازدهم به فرض‌های ماده، هندسه و دما وابسته است. برای ادعای عمر مجاز و ضریب شکست، داده‌های آزمون و هندسهٔ عیب نیاز است.

۵. روش آزمون از چارچوب عمومی ISO 5389 استفاده می‌کند. برای اعلام انطباق رسمی، متن کامل استاندارد و شواهد آزمون لازم است.
"""
(D/'Guide.md').write_text(txt,encoding='utf-8-sig')
with zipfile.ZipFile('M701JAC-Report-Kit.zip','w',zipfile.ZIP_DEFLATED) as z:
 for folder in ['Results5','Design7','Design7/results','Run37','Design7/validation']:
  for p in P(folder).iterdir():
   if p.is_file() and p.suffix in ('.html','.md','.pdf','.csv') and p.stat().st_size<4000000:
    z.write(p)
 for p in G.glob('*.svg'):z.write(p)
 z.writestr('START.txt','از Results5/Guide.md و Results5/Report.pdf شروع کنید. نمودارها در Results5/Figures هستند. فایل‌های حجیم ANSYS و مدل‌ها در بستهٔ کامل قرار دارند.'.encode('utf-8-sig'))
with zipfile.ZipFile('M701JAC-Report-Kit.zip') as z:
 assert z.testzip() is None
 print(len(z.namelist()),'report files CRC OK')

