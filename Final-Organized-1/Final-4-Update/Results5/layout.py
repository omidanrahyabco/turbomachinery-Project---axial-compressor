from report import *
def render(raw,root=''):
 out=[];mode=''
 for t in raw.splitlines()+['']:
  m='table' if t.startswith('|') else 'pre' if t.startswith('    ') else ''
  if m!=mode:
   if mode:out.append('</'+mode+'>')
   if m:out.append('<'+m+'>')
   mode=m
  if not t.strip():continue
  t=html.escape(t)
  t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda x:'<a href="'+('' if x[2].startswith('http') else root)+x[2]+'">'+x[1]+'</a>',t).replace('**','')
  if m=='table':
   if re.match(r'\|\s*:?-',t):continue
   out.append('<tr>'+''.join('<td dir="auto">'+y.strip()+'</td>' for y in t.strip('|').split('|'))+'</tr>')
  elif m:out.append(t.strip()+'\n')
  elif t.startswith('#'):out.append('<h2>'+t.lstrip('# ')+'</h2>')
  else:out.append('<p>'+t+'</p>')
 return ''.join(out)
style="""<!doctype html><html lang=fa dir=rtl><meta charset=utf-8><title>M701JAC | گزارش بازطراحی</title><style>
@page{size:A4;margin:14mm 15mm}*{box-sizing:border-box}body{margin:auto;background:#e1eaec;color:#16344a;font:13.5px/1.72 Tahoma,Arial}section{background:white;margin:20px auto;width:210mm;padding:15mm;min-height:288mm;break-before:page}section:first-of-type{break-before:auto}header{border-bottom:3px solid #118376;padding-bottom:7px;display:flex;justify-content:space-between;font:bold 14px Arial;color:#118376}h2{font-size:19px;line-height:1.6;margin:14px 0 8px}h2:first-of-type{font-size:23px}a{color:#086d66;text-decoration:none}p{margin:8px 0}pre{direction:ltr;text-align:left;padding:10px 14px;border-left:4px solid #148b7d;background:#edf6f5;font:13px/1.4 Consolas;white-space:pre-wrap}table{border-collapse:collapse;width:100%;font-size:12px;line-height:1.65}td{padding:6px 4px;text-align:center;border-bottom:1px solid #d4e0e3}tr:nth-child(odd){background:#f0f5f7}tr:first-child{color:white;background:#183e55;font-weight:bold}td:dir(ltr){direction:ltr}svg{width:100%;direction:ltr} @media print{body{background:white;print-color-adjust:exact;-webkit-print-color-adjust:exact}section{width:auto;padding:0;margin:0;min-height:0}}</style>"""
pages=[]
def page(md,rt='',fig=''):
 pages.append('<section><header><span>پژوهش طراحی کمپرسور محوری</span><span dir=ltr>M701JAC   /   %02d</span></header>'%(len(pages)+1)+render(md,rt)+fig+'</section>')
def part(txt,start,stop=''):
 t=txt[txt.index(start):];return t[:t.index(stop)] if stop else t
rt='../Design7/'
rep=read('Design7/README.md')
calc=read('Design7/calculations.md')
test=read(D/'ISO5389.md')
mats=read(D/'materials.md')
r37=read('Run37/README.md')
page("""# عملکرد کمپرسور ۱۵ طبقهٔ M701JAC
## جمع‌بندی برای گزارش و ارائه

در شرایط مرجع ISO، حل مستقیم با ضرایب قبلی توان ۴۴۷٫۵۱۶ مگاوات را در برابر ۴۴۸ مگاوات کاتالوگ پیش‌بینی می‌کند. اختلاف ۴۸۴ کیلووات است. با تنظیم مجدد، نسبت فشار به ۲۵ می‌رسد. نزدیک بودن خروجی تنظیم‌شده به کاتالوگ حاصل استفاده از همان داده‌ها در حل معکوس است.

برای روز گرم تهران، مدل توان ۳۳۴٫۳۷ مگاوات و نسبت فشار ۲۲٫۹۱ می‌دهد. کاهش توان ۲۵٫۳۶٪ نسبت به ISO، اثر شرایط محیطی و فرض‌های تطبیق سیکل است. این نقطه دادهٔ تضمینی سازنده ندارد.

## شواهد و حدود نتیجه
| موضوع | نتیجهٔ قابل استفاده | محدودیت |
|---|---|---|
| هندسه | ضخامت هفت روتور، ۳۰ جامد، ۱۲۰ کنترل لقی | گذرای راه‌اندازی بررسی نشده |
| اعتبارسنجی | حل سه فشار Rotor 37 و مقایسهٔ 74A | خطای بازده و محدودیت دادهٔ آزمایش |
| جریان | حل مستقل ردیف‌ها در دو محیط | اختلاف دبی و نبود استقلال شبکه |
| نقشه | ۱۹ خط دور از ۲۰ حالت مورد بررسی | حد سرج واقعی نامعلوم |
| دوام | غربال ۳۶۰ حالت دیسک و هفت تغییر فرکانسی | بارگذاری کامل و عمر مجاز نامعلوم |

## نتیجه برای تصمیم طراحی

اختلاف چشمگیر بازده در R1 در نقطهٔ ISO دیده می‌شود. بازده حاصل از CFD حدود ۱۳٫۶۴ واحد درصد زیر مدل یک‌بعدی است. پیش از تغییر ضرایب افت باید مقایسه در دبی یکسان و روی شبکه‌های ریزتر تکرار شود.

در غربال دیسک R12 با اختلاف دمای ۶۰ کلوین، نسبت تسلیم به تنش کمتر از یک شد. همچنین فاصلهٔ فرکانسی S11 فقط ۰٫۵۷۵٪ است. بنابراین این مجموعه برای گزارش پژوهشی و بازبینی مهندسی کاربرد دارد و تأیید ایمنی، ساخت یا بهره‌برداری نمی‌دهد.

## راهنمای مطالعه

صفحات ۲ تا ۴ به کاتالوگ و حل معکوس می‌پردازند. صفحات ۵ و ۶ روش آزمون و عدم قطعیت را شرح می‌دهند. صفحات ۷ تا ۱۰ شواهد جریان و صفحات ۱۱ تا ۱۴ هندسه، نقشه، ارتعاش و مواد را پوشش می‌دهند. جدول‌ها و پیوندهای محلی در نسخهٔ HTML قابل دسترسی‌اند.
""")
page(read('Design7/catalogue.md'),rt)
page(part(calc,'# دفتر','## ۳.'),rt)
page(part(calc,'## ۳.'),rt)
page(part(test,'# صورت','## دو بودجه'))
page(part(test,'## دو بودجه')+'\n## حساسیت تک‌عاملی\n'+part(rep,'[سی سناریو','در بازه‌های').replace('](results/','](../Design7/results/'))
page('# آزمون‌های NASA\n'+part(rep,'در [۱۳ نقطه','## اجرای مجدد').replace('](validation/','](../Design7/validation/').replace('](results/','](../Design7/results/')+'\n## نتایج CFX برای Rotor 37\n'+part(r37,'| خروجی kPa').replace('](','](../Run37/')+'\n\n[شرح حل و تلاش‌های ردشده](../Run37/README.md)')
page(part(s,'## مسیر Workbench','## مسیر بازبینی'))
page(part(s,'## مقایسه','## مسیر Workbench'))
def chart(rows,x,y,title):
 vals=[v for _,l in rows for v in l]
 X=[float(r[x]) for r in vals];Y=[float(r[y]) for r in vals]
 def xy(t,vs):return (float(t)-min(vs))/(max(vs)-min(vs))
 g='<svg viewBox="0 0 680 285" xmlns="http://www.w3.org/2000/svg" style="font:13px Arial"><text x="56" y="19">'+title+'</text>'
 for i in range(6):
  u=i/5;h=234-190*u
  g+=f'<path d="M58 {h}H653" stroke="#dae3e6"/><text x="9" y="{h+4}">{min(Y)+u*(max(Y)-min(Y)):.2f}</text><text x="{58+595*u}" y="252" text-anchor="middle">{min(X)+u*(max(X)-min(X)):.2f}</text>'
 for j,(label,l) in enumerate(rows):
  col=['#087b73','#d67331','#3855a6','#b44261','#73508b'][j]
  pts=' '.join(f"{58+595*xy(r[x],X):.1f},{234-190*xy(r[y],Y):.1f}" for r in sorted(l,key=lambda r:float(r[x])))
  g+=f'<polyline fill="none" stroke-width="2.6" stroke="{col}" points="{pts}"/><text x="{60+j*128}" y="278" fill="{col}">{label}</text>'
 return g+'</svg>'
pr=data(D/'profiles.csv')
graphs=''
for y,label in [('Mrel','Relative Mach'),('p_Pa','Static pressure (Pa)')]:
 graphs+=chart([(r['row']+' '+('ISO' if r['case']=='iso' else 'Hot'),[v for v in pr if v['site']==r['case'] and v['row']==r['row'] and v['span']=='0.9' and v['pitch']=='0.5']) for r in a],'x_c',y,label+'   /   x/c')
put('Flow.html',style+'<section>'+graphs+'</section>')
page('# محل احتمالی شوک در گذرگاه\nدر هر دو نمودار، محور افقی فاصلهٔ محوری از لبهٔ حمله تقسیم بر وتر محوری است. مسیر از ۹۰٪ ارتفاع و وسط گام می‌گذرد. افت ماخ را همراه با افزایش فشار در همان بازه بخوانید. این مقایسه به محل نمونه‌برداری و تفکیک شبکه حساس است.',fig=graphs)
page('# کنترل هندسه و لقی گرم\n'+part(rep,'هدف،','۱. [ضرایب')+part(rep,'۳. [هندسه','[سی سناریو')+part(rep,'در بازه‌های','[خطوط دور'),rt)
sp=data('Design7/results/speedlines.csv')
g=''
for site in names:
 v=[r for r in sp if r['point']==site]
 g+=chart([(k+' rpm',[r for r in v if r['rpm']==k]) for k in sorted(set(r['rpm'] for r in v))],'mdot','PR',site+'   /   PR vs mass flow (kg/s)')
page('# نقشهٔ مدل و حد خفگی\n'+part(rep,'[خطوط دور','## ارتعاش')+'برای تهران گرم در ۲۵۵۰ دور بر دقیقه شاخهٔ معتبر به دست نیامد. منحنی‌ها فقط نقاط محاسبه‌شده را به هم متصل می‌کنند.',rt,g)
m='| ردیف | تحریک | مود | ND | فرکانس Hz | فاصله % | حد % |\n|---|---|---|---|---|---|---|\n'
for v in data('Design7/results/modal_comparison.csv'):
 if v['source_version']=='Trial':m+='|'+ '|'.join([v[k] for k in ('row','excitation','mode','ND')]+[f"{float(v[k]):.2f}" for k in ('Hz','margin_pct','threshold')])+'|\n'
page(part(rep,'## ارتعاش','### دیسک')+m,rt)
page(part(rep,'### دیسک','[برگهٔ سازنده')+part(mats,'## تمایز')+'\n\n[جدول کنترل منابع مواد](../Results5/materials.md)\n\n'+part(rep,'[برگهٔ سازنده','## اعتبارسنجی'),rt)
put('Report.html',style+''.join(pages)+'</html>')
out=D.resolve()/'Report.pdf'
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
 subprocess.run([r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--disable-gpu','--no-pdf-header-footer','--user-data-dir='+tmp,'--print-to-pdf='+str(out),(D/'Report.html').resolve().as_uri()],creationflags=subprocess.CREATE_NO_WINDOW,timeout=70,check=True,stderr=subprocess.DEVNULL)
print('PDF',[(i+1,len(p.extract_text())) for i,p in enumerate(PdfReader(out).pages)])


