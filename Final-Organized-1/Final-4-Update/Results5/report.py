from pathlib import Path as P
import re,csv,html,subprocess,tempfile,sys
from pypdf import PdfReader
D=P('Results5')
def data(name):return list(csv.DictReader(open(name,encoding='utf-8-sig')))
def read(n):return P(n).read_text(encoding='utf-8-sig')
def put(n,s):(D/n).write_text(s,encoding='utf8')
a=data(D/'comparison.csv')
sh=data(D/'shock.csv')
names={'iso':'ISO','tehran_hot':'تهران گرم'}
s="""# ارزیابی کمپرسور M701JAC در ISO و تهران

برای شروع [گزارش چاپی](Report.pdf) یا [نسخهٔ قابل کپی](Report.html) را باز کنید. [کاتالوگ](../Design7/catalogue.md) و [دفتر حل](../Design7/calculations.md) ورودی‌ها و محاسبات را نشان می‌دهند. [نتایج آزمون](test.csv)، [مسیر توان](work_trace.csv)، [عدم قطعیت ابزار فرضی](measurement_uncertainty.csv) و [عدم قطعیت طراحی](input_uncertainty.csv) در همین پوشه‌اند.

## مقایسهٔ ردیف‌ها

فشار خروجی هدف از مدل یک‌بعدی گرفته شد. دبی آزاد بود. در جدول اول مقادیر داخل هر جفت به ترتیب CFD و مدل یک‌بعدی هستند. بازده کل به کل برای هر دو مدل با گرمای ویژهٔ ثابت محاسبه شد. این بازده فقط به همان روتور تعلق دارد.

| ردیف | محیط | دبی kg/s | نسبت فشار | بازده % | زاویهٔ مطلق ° |
|---|---|---|---|---|---|
"""
err="""
| ردیف | محیط | Δدبی % | ΔPR % | Δبازده، واحد درصد | Δزاویه ° | تکرار | عدم توازن جرم % | x/c |
|---|---|---|---|---|---|---|---|---|
"""
for r in a:
 row=r['row'];case=r['case'];f=lambda k:float(r[k])
 c=next(i for i in sh if i['site']==case and i['row']==row and i['span']=='0.9' and i['pitch']=='0.5')
 h=f"| {row} | {names[case]} |"
 pair=lambda k,n,v=1:f"{v*f(k):.{n}f} / {v*f('ML_'+k):.{n}f}"
 s+=h+f" {pair('flow',2)} | {pair('PR',4)} | {pair('eta',2,100)} | {pair('angle',2)} |\n"
 err+=h+f" {f('flow_error_pct'):+.3f} | {f('PR_diff_pct'):+.3f} | {f('eta_diff_pts'):+.2f} | {f('angle_error_deg'):+.2f} | {r['iterations']} | {f('imbalance'):.5f} | {c['x_c'] or '—'} |\n"
s+=err+"""
اختلاف‌ها از تفاضل CFD و مدل یک‌بعدی به دست آمده‌اند. برای دبی و PR این تفاضل بر مقدار مدل تقسیم شده است. در R1 شرایط ISO، کاهش دبی ۳٫۸۵٪ با افت بازده ۱۳٫۶۴ واحد درصد همراه است. نزدیکی نسبت فشار به تنهایی مؤید صحت مدل تلفات نیست. مقایسه در دبی همسان به جاروب فشار پشت روتور نیاز دارد. این حل‌ها مستقل‌اند و خروجی R1 مستقیماً به R2 منتقل نشده است.

    PR = Pt2 / Pt1
    ηtt = (PR^(R/cp) − 1) / (Tt2/Tt1 − 1)
    α ≈ atan2((ȳ Vz − z̄ Vy)/√(ȳ²+z̄²), Vx)

فشار و دمای کل و مؤلفه‌های سرعت مطلق میانگین جرمی‌اند. زاویه از این مؤلفه‌ها تقریب زده شد. ستون آخر محل احتمالی شوک در ۹۰٪ ارتفاع و وسط گام است. خط تیره یعنی جهشی مطابق معیار یافت نشد. مدل یک‌بعدی مکان شوک را تعیین نمی‌کند.

## مسیر Workbench و CFX

برای [Rotor 37](../Run37/README.md) باز کردن مستقیم Setup و تصریح چارچوب ثابت ورودی، پس از ایجاد میدان اولیه با دبی معلوم، حل را ممکن کرد. در R2 دستور اولیه هر دو طرف تناوبی را PER2 خوانده بود. در correct.ccl طرف اول PER1 و طرف دوم PER2 شد. فایل ورودی حل از CFX-Pre صادر شد. در تلاش اول ذخیرهٔ پروژه به علت فراخوانی SaveAs خطا داد. نسخه‌های اصلاحی با Save در پوشهٔ Fixed ذخیره شدند. فایل‌های case.def و R2.wbpj اولیهٔ R2 برای اجرا مناسب نیستند.

هندسه از مقاطع طرح هفت روتور ساخته شد. در Workbench 2024 R2 برای هر محیط یک گذرگاه مستقل با لقی گرم، محور X، تناوب GGI و شبکهٔ سه‌بعدی تولید شد. سرعت ۳۰۰۰ دور بر دقیقه، هوا ایده‌آل، انرژی کل، آشفتگی SST و جهت ورودی در چارچوب ثابت انتخاب شد. حل با CFX-Solver مستقل روی چهار هسته اجرا شد. وضعیت سلول Solution در Workbench برای تشخیص همگرایی کافی نیست.

| ردیف | محیط | گره | المان | پروندهٔ پروژه | حل | گزارش حل |
|---|---|---|---|---|---|---|
"""
for r in a:
 row=r['row'];case=r['case'];d=P('Run'+row)/case
 b='case' if row=='R1' else 'rotor'
 wb='R1.wbpj' if row=='R1' else 'Fixed/R2.wbpj'
 n,e=re.search(r'mesh: (\d+) nodes, (\d+) elements',read(d/'mesh_log.txt')).groups()
 assert r['converged']=='True' and (d/wb).exists() and (d/(b+'_001.res')).stat().st_size>1000000
 s+=f"|{row}|{names[case]}|{n}|{e}|[Workbench](../{d.as_posix()}/{wb})|[نتیجه](../{d.as_posix()}/{b}_001.res)|[تکرارها](../{d.as_posix()}/{b}_001.out)|\n"
s+="""
برای استخراج [پروفیل‌ها](profiles.csv) میدان گره‌ای در ۵۰، ۸۰ و ۹۰ درصد ارتفاع و کسرهای گام ۰٫۲۵، ۰٫۵ و ۰٫۷۵ نمونه‌برداری شد. در هر نقطه از ده همسایه با وزن معکوس مجذور فاصله و تکرار تناوبی استفاده شد. در پنجره‌ای به طول ۸٪ وتر محوری، افت ماخ نسبی از بالای ۱٫۰۲ به زیر ۰٫۹۸ همراه افزایش فشار استاتیک بیش از ۵٪ بررسی شد. بیشترین حاصل‌ضرب افت ماخ و افزایش فشار به عنوان [نامزد شوک](shock.csv) ثبت شد. وابستگی به شبکه و مسیر نمونه‌برداری باقی است.

## مسیر بازبینی

۱. [گزارش هندسه و سازه](../Design7/README.md) و [مقایسهٔ مودها](../Design7/results/modal_comparison.csv) را همراه [جدول لقی](../Design7/results/all_clearances.csv) بخوانید. [کنترل مواد](materials.md) حد اعتبار تخمین عمر را مشخص می‌کند.

۲. [تکرار تنظیم](../Design7/results/loop_history_calibration.csv)، [تکرار لقی](../Design7/results/loop_history_clearance.csv)، [حل مستقیم](../Design7/results/forward.csv) و [مسیر طبقات](../Design7/results/stage_trace.csv) را با [روش آزمون](ISO5389.md) تطبیق دهید.

۳. برای مرور CFD فایل‌های res را مستقیم با CFD-Post باز کنید. برای حل مجدد در یک کپی خالی از فایل def متناظر و init.ccl استفاده کنید. فرمان نمونه در پوشهٔ R2 چنین است.

    cfx5solve -def rotor.def -ccl init.ccl -par-local -partition 4 -batch

در R1 نام فایل case.def است. برای بازسازی کار در مسیری دیگر، مسیرهای مطلق ژورنال‌ها و فایل‌های استخراج را تغییر دهید. اجراهای ناموفق برای بررسی سابقه نگهداری شده‌اند. [مقایسه](comparison.csv) از summary.csv هر چهار حالت با extract.py ساخته می‌شود. test.py نیز با داده‌های Design7 از ریشهٔ پروژه اجرا می‌شود. محیط محاسباتی و مجوز ANSYS در بسته نیستند.
"""
put('README.md',s)

