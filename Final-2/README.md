# فاینال ۲ | Final 2

## آخرین مدل ساخته‌شده • G633

[دانلود بسته کامل سالیدورک](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/final-2/Final-2/outputs/Gap633/SolidWorks633.zip) · [قطعات و اسمبلی‌های مجزا](outputs/Gap633/Native) · [STEP مونتاژ](outputs/Gap633/Assembly633.stp) · [STEP تک‌بدنه](outputs/Gap633/SingleBody) · [برنامه ادامه پروژه](Roadmap.md)

![نمای برش‌خورده مدل جدید](outputs/Gap633/Cutaway.png)

بسته را کامل استخراج کنید و در SolidWorks 2025 فایل `Native/G633_Full.SLDASM` را باز کنید. زیرمونتاژ گردان `G633_rot` و زیرمونتاژ ثابت `G633_stat` همراه ۳۲ قطعه در همان پوشه قرار دارند. در صورت درخواست مسیر مرجع، پوشهٔ Native استخراج‌شده را انتخاب کنید. [نمای سالیدورک](outputs/Gap633/SolidWorks.png) · [نمای بدون پوسته](outputs/Gap633/Blading.png) · [نمای نزدیک](outputs/Gap633/Detail.png)

| مرحله | مدارک و نتایج |
|---|---|
| ۰۹ | [گزارش فاصله‌ها](outputs/spacing/report.html)، [کد و داده‌ها](outputs/M701JAC-spacing.zip)، [مقایسه طول ثابت](outputs/spacing/fixed_length.csv) |
| ۱۰ | [کنترل ۲۹ فاصله](outputs/Gap633/SpacingCheck.csv)، [ریشه و لقی هر ردیف](outputs/Gap633/Attachments.csv)، [پره‌های STEP](outputs/Gap633/Blades) |
| ۱۱ | [مونتاژ اصلی](outputs/Gap633/Native/G633_Full.SLDASM)، [راهنمای فارسی](outputs/Gap633/Guide_FA.html)، [کدهای مدل‌سازی و کنترل](work) |
| ۱۲ | [بازیابی فایل تک‌بدنه](outputs/Gap633/SingleBody)، [اثر انگشت فایل‌ها](outputs/Gap633/Checksums.txt) |

فایل‌های HTML را دانلود و محلی باز کنید. برای G633، نسبت فاصلهٔ درون مرحله به وتر محوری روتور ۰٫۶۳۳۲۹ انتخاب شد. فاصله‌های بین مراحل حفظ شدند. طول مسیر پره‌دار ۳۲۲۹٫۹۶۷ میلی‌متر است. این هندسه بازطراحی دانشگاهی است. نسبت فاصله از یک مدل تقریبی به دست آمد و با اندازه‌گیری سازنده تأیید نشده است. طراحی جایگزین طول ثابت صرفاً سناریوی عددی است.

**محدودیت تحلیل** — پل موقت در Locked633، روتور را به پوسته قفل می‌کند. برای دوران، ارتعاش یا جریان از هندسهٔ مستقل شروع کنید. حجم‌های سیال نسخهٔ قبلی با فاصله‌های جدید سازگار نیستند. شفت و نشیمن پره‌ها ساده‌سازی شده‌اند. ورود به ANSYS و تأیید ساخت هنوز انجام نشده است.

## نسخه قبلی و تاریخچه مراحل ۰۱ تا ۰۸


بازطراحی دانشگاهی کمپرسور محوری ۱۵ مرحله‌ای Mitsubishi M701JAC، نسخه ۴۴۸ مگاوات، ۵۰ هرتز، ۳۰۰۰ دور بر دقیقه

![مونتاژ در سالیدورک با پوسته مخفی](outputs/SolidWorks.png)

## دریافت مدل

| کاربرد | دانلود | راه شروع |
|---|---|---|
| SolidWorks 2025 | [مونتاژ و ۳۲ قطعه](outputs/SolidWorks-15.zip) | کل بسته را استخراج کنید و Native/M701JAC_15.SLDASM را باز کنید. |
| Mechanical | [جامدها و مراحل](outputs/Mechanical-15.zip) | برای کل دستگاه از [FullAssembly.stp](outputs/CAD/FullAssembly.stp) و برای یک پره از [Blades](outputs/CAD/Blades) استفاده کنید. |
| Fluent | [حجم‌های سیال](outputs/Fluent-15.zip) | ابتدا [سکتور R1](outputs/CAD/Fluid/R1.stp) و [راهنمای فارسی](outputs/CAD/ANSYS_FA.html) را دانلود کنید. HTML را محلی باز کنید. |
| بازتولید مدل | [کد CAD](outputs/CAD-source.zip) | برای نسخه کامل، پوشه‌های outputs و work را کنار هم نگه دارید. |

## مسیر کار به ترتیب ثبت در Git

1. [بانک شواهد](outputs/M701JAC-evidence.html) و [داده‌ها](outputs/M701JAC-evidence.json) مشخصات سازنده را از اطلاعات خانواده و سناریوهای محاسباتی جدا می‌کنند. [صفحه محصول](https://power.mhi.com/products/gasturbines/lineup/m701j) و [کاتالوگ](https://power.mhi.com/catalogue/pdf/gtcc.pdf) مبنای مقایسه‌اند.
2. [مدل اولیه](outputs/M701JAC-calculations.zip) شامل [نتایج مراحل](outputs/stages.csv)، [حساسیت](outputs/sensitivity.csv) و [نمودار دهالر](outputs/deHaller.svg) است.
3. [تحلیل دینامیک گاز](outputs/M701JAC-Mach.zip) و [نمودارهای تعاملی](outputs/Mach.html) به هندسه اولیه مربوط‌اند. سناریوی شوک قائم، وقوع شوک در ماشین واقعی را ثابت نمی‌کند.
4. [بازطراحی](outputs/M701JAC-redesign.zip) با [۴۰۹۶ گزینه](outputs/candidates.csv)، [تکرارها](outputs/iterations.csv) و [کنترل مستقل از گرد کردن ورودی‌ها](outputs/forward_check.csv) انجام شد. مرجع ساخت، [جدول ۳۰ ردیف](outputs/blade_rows.csv) و [مقاطع](outputs/sections.svg) است. نتایج مراحل ۲ و ۳ را به این هندسه نسبت ندهید.
5. [مدل‌ساز](outputs/build_cad.py) از مقاطع شعاعی، ۱۵ روتور و ۱۵ استاتور می‌سازد. [مدل بدون پوسته](outputs/CAD/FullRotorStator.stp) و [فایل‌های هر مرحله](outputs/CAD/Stage) جداگانه در دسترس‌اند.
6. [شرایط مرزی](outputs/CAD/BC_reference.csv)، [ناحیه‌ها](outputs/CAD/zones.csv) و [کنترل هندسه](outputs/CAD/verification.csv) را پیش از مش‌بندی بررسی کنید. محور دوران X مثبت و واحد طول میلی‌متر است. در Air360 هر ردیف از چندین حجم تشکیل شده است. اتصال داخلی هر ردیف و سطح مشترک روتور و استاتور را جداگانه تعریف کنید.
7. [کد مونتاژ](work/BuildSw.cs) و [کنترل آن](work/CheckSw.cs) برای SolidWorks 2025 با Interop نوشته شده‌اند. مونتاژ شامل ۴۲۱۴ پره و دو جزء هاب و پوسته است. قطعات از STEP وارد شده‌اند و تاریخچه پارامتریک بومی ندارند.
8. [فهرست SHA-256](SHA256SUMS) برای کنترل فایل‌ها پس از دریافت است.

## تفسیر نتایج

نسبت فشار ۲۵، توان ۴۴۸ مگاوات و دبی اگزوز ۷۶۵ کیلوگرم بر ثانیه هدف برازش بودند. در [اجرای مجدد با ورودی‌های گرد شده](outputs/forward_check.csv)، این سه مقدار به ترتیب ۲۴٫۹۸۹۵، ۴۴۷٫۹۷۲ و ۷۶۵٫۰۱۰ شدند. دمای اگزوز ۶۶۲٫۶۷ درجه در برابر ۶۶۳ و نرخ حرارتی ۸۲۲۵٫۸۷ در برابر ۸۱۸۲ کیلوژول بر کیلووات‌ساعت به دست آمد. دبی هوای مدل حدود ۷۴۴٫۵۳ کیلوگرم بر ثانیه است. راندمان پلی‌تروپیک ۰٫۸۶، توزیع چرخش و ضخامت‌ها فرض طراحی‌اند. انطباق کلی، یکتایی هندسه را تضمین نمی‌کند.

کنترل هندسی شامل بازخوانی تک‌پره‌ها و حجم‌های سیال و مقایسه سطوح تناوبی بوده است. مش، حل CFD، تنش، ارتعاش، عمر خستگی و تأیید حاشیه سرج هنوز انجام نشده‌اند. اثر راهنمای ورودی با زاویه جریان اعمال شده است. اتصال ریشه، دیسک، محور، یاتاقان و برداشت هوا در مدل وجود ندارند. برای تحلیل سازه، قیود و بارهای واقعی باید جداگانه تعیین شوند.

## بازتولید

در یک کپی کاری از Final-2 با Python 3.12 و NumPy و cadquery-ocp-novtk==8.0.1.1.0، دستورات زیر را اجرا کنید. فایل‌های تولیدی ممکن است بازنویسی شوند. برای بازسازی محاسبات قدیمی، M701JAC.py و سپس gas_path.py را جداگانه در outputs اجرا کنید.

```sh
python outputs/redesign.py
python outputs/build_cad.py
python outputs/air360.py
python outputs/conditions.py
python outputs/verify_step.py
python work/package.py
```
