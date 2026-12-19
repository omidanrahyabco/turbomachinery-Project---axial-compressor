from pathlib import Path
import csv,zipfile,hashlib
from PIL import Image
o=Path('outputs/Gap633')
im=Image.open('work/G633.bmp');im.save(o/'SolidWorks.png')
def read(name):return list(csv.DictReader((o/name).open()))
a=read('Attachments.csv');gap=read('SpacingCheck.csv')
assert len(a)==30 and len(gap)==29
assert sum(int(x['blade_count']) for x in a)==4214
mn=lambda k:min(float(r[k]) for r in a)
ng=min(float(r['STEP_envelope_mm']) for r in gap)
err=max(abs(float(r['target_mm'])-float(r['mid_gap_mm'])) for r in gap)
print(ng,err,mn('neighbor_distance_mm'),mn('tip_clearance_radial_mm'))
(o/'Guide_FA.html').write_text(f"""<!doctype html><html dir=rtl lang=fa><meta charset=utf-8><title>G633 | M701JAC</title>
<style>body{{font:16px/2 Tahoma,Arial;color:#19354b;margin:4% auto;max-width:880px}}h2{{color:#087373}}img{{width:100%}}strong{{color:#ab4018}}bdi{{font-family:Consolas}}</style>
<h1>کمپرسور محوری ۱۵ مرحله‌ای • G633</h1><img src="Cutaway.png">
<p>در نمای برش، روتورها آبی روشن و استاتورها طلایی هستند. برای باز کردن مونتاژ، همهٔ فایل‌های بسته را با ساختار پوشه‌ها استخراج کنید و در سالیدورک ۲۰۲۵ فایل <bdi>Native/G633_Full.SLDASM</bdi> را باز کنید. قطعات واردشده از نوع جامد هستند و تاریخچهٔ پارامتری ساخت پره ندارند. برای دیدن داخل، پوسته را مخفی یا Section View را روشن کنید.</p>
<h2>مونتاژ و اتصال</h2>
<p>مجموعهٔ rot از ۲۰۵۶ پره و یک درام با دو سرشفت توخالی تشکیل شده است. مجموعهٔ stat شامل ۲۱۵۸ پره و پوسته است. پره‌ها در موقعیت طراحی تثبیت شده‌اند. تماس اسمی سطح ریشه با تکیه‌گاه، جایگزین مدل قفل مکانیکی واقعی ریشه، شیار، جوش یا اتصال پیچ‌شده نیست. تنظیم Fixed در سالیدورک قید مرزی تحلیل اجزای محدود ایجاد نمی‌کند.</p>
<p>اندازه‌ها به میلی‌متر و محور دوران X است. ورودی در صفر و انتهای مسیر پره‌دار در ۳۲۲۹٫۹۶۷ قرار دارد. دو سرشفت در هر انتها ۲۴۰ میلی‌متر بیرون آمده‌اند. قطر بیرونی فرضی سرشفت ۷۰۰ و قطر سوراخ ۴۲۰ است. ضخامت شعاعی پوسته ۳۰ و ضخامت اسمی درام در بخش میانی ۴۰ است. هندسهٔ شفت، جان‌های انتهایی و لقی‌ها فرض بازطراحی دانشگاهی‌اند.</p>
<h2>کنترل فاصله و لقی</h2>
<p>نسبت فاصلهٔ روتور تا استاتور به وتر محوری روتور در شعاع میانگین ۰٫۶۳۳۲۸۹۷۷۵ است. ۱۴ فاصلهٔ بین مراحل قبلی حفظ شده‌اند. اختلاف محاسباتی ۲۹ فاصله با جدول هدف کمتر از یک میلیونیم میلی‌متر است. این خطای مختصات مدل بوده و تلرانس ساخت محسوب نمی‌شود. کمترین فاصلهٔ پوش محوری جامدات مجاور {ng:.3f} و کمترین فاصلهٔ پره‌های همسایه در یک ردیف {mn('neighbor_distance_mm'):.3f} است. لقی شعاعی انتهای آزاد هر ردیف برابر ۰٫۸ درصد کوچک‌ترین ارتفاع مسیر در دو مرز ردیف با سقف ۱٫۵ و حداقل حاصل {mn('tip_clearance_radial_mm'):.3f} است. در حالت داغ و تحت بار کنترل نشده است.</p>
<h2>انتخاب فایل برای تحلیل</h2>
<p><bdi>Assembly633.stp</bdi> نسخهٔ جداگانهٔ مونتاژ با ۴۲۱۶ جامد است. برای تحلیل مکانیکی، تماس ریشه‌های روتور با درام و ریشه‌های استاتور با پوسته باید متناسب با هدف حل تعریف شود. به نوک آزاد پره‌ها قید اتصال ندهید. سرعت ۳۰۰۰ دور بر دقیقه فقط برای مجموعهٔ گردان است. برای Fluent ابتدا حجم سیال، ناحیه‌های گردان و ساکن و فصل مشترک‌ها باید ساخته شوند. حجم‌های سیال نسخهٔ پیشین با این هندسه منطبق نیستند.</p>
<p><bdi>Locked633.stp</bdi> جداگانه عرضه شده و دارای یک جسم بسته است. یک پل موقت در بازهٔ محوری منفی ۳۰ تا صفر و عرض ۴۴ در امتداد Z، درام را به پوسته در سمت مثبت Y متصل کرده است. سطح اتصال پل در هر طرف ۱۵ میلی‌متر همپوشانی شعاعی با پیشانی دارد. <strong>فقط برای کار با هندسهٔ قفل‌شده استفاده شود. این پل مسیر بار مصنوعی ایجاد می‌کند. از این فایل برای پیش‌بینی تنش و ارتعاش ماشین در حال دوران یا حل جریان استفاده نکنید.</strong></p>
<p>کنترل هندسهٔ مدل یکپارچه با OpenCascade و بررسی مستقل ساختار STEP انجام شده است. یک پوسته، ۱۷۰۲۵ سطح متصل و ۳۸۳۸۳ لبه با دو جهت مخالف ثبت شده است. آزمون ورود به ANSYS و تحلیل فیزیکی انجام نشده‌اند.</p>
<h2>نمای سالیدورک</h2><img src="SolidWorks.png"></html>""",encoding='utf8')
files=[p for p in (o/'Native').glob('G633_*') if p.suffix.upper() in ('.SLDPRT','.SLDASM')]
assert len(files)==35
files+=list(o.glob('*.png'))+list(o.glob('*.csv'))+[o/'Guide_FA.html']
with zipfile.ZipFile(o/'SolidWorks633.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.relative_to(o))
with zipfile.ZipFile(o/'SolidWorks633.zip') as z:assert z.testzip() is None
print('packaged',len(files))
