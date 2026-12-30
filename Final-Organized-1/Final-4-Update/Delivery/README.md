# راهنمای تحویل نهایی M701JAC

[گزارش فارسی ۱۴ صفحه‌ای](../Results5/Report.pdf) · [بستهٔ سبک ۹۱ فایلی](M701JAC-Report-Kit.zip) · [متن ۱۰ اسلاید](Slides.md) · [وضعیت و محدودیت‌ها](../Results5/Status.md)

## مسیر مطالعه

| ترتیب | هدف | فایل |
|---|---|---|
| ۱ | از پیشنهاد اولیه تا انتخاب ماشین و تغییر نسخه‌ها | [تاریخچهٔ پروژه](../../) |
| ۲ | مقایسهٔ مشخصات و محاسبات از روی کاتالوگ | [کاتالوگ](../Results5/Catalogue.pdf)، [معادلات](../Results5/Equations.pdf)، [تکرار تنظیم](../Design7/results/loop_history_calibration.csv)، [حل مستقیم](../Design7/results/forward.csv) |
| ۳ | بازطراحی پره، لقی و کنترل ابعاد | [هندسه](../Design7/CAD/)، [TurboGrid](../Design7/cfd/turbogrid/)، [لقی](../Design7/results/all_clearances.csv) |
| ۴ | اعتبارسنجی | [مش Rotor 37](../../ANSYS/Rotor37/01-Mesh/)، [سه فشار حل‌شده](../Run37/)، [نتایج سه طبقهٔ 74A](../Design7/results/NASA74A.csv) |
| ۵ | دسترسی به چهار حل مستقل ISO و تهران گرم | [R1](../RunR1/)، [R2](../RunR2/)، [گزارش CFD](../Results5/CFX.pdf)، [جدول اختلاف](../Results5/comparison.csv)، [محل احتمالی شوک](../Results5/shock.csv) |
| ۶ | آزمون مجازی و عدم قطعیت | [روش و منابع](../Results5/ISO5389.md)، [حساسیت](../Results5/input_uncertainty.csv)، [نقشه](../Design7/results/speedlines.csv) |
| ۷ | سازه و ارتعاش | [مواد](../Results5/materials.md)، [غربال عمر دیسک](../Design7/results/disc_screen.csv)، [مودها](../Design7/results/modal_comparison.csv) |
| ۸ | آماده‌سازی گزارش و ارائه | [راهنمای استفاده](../Results5/Guide.md)، [شکل‌های برداری](../Results5/Figures/)، [نسخهٔ HTML](../Results5/Report.html) |

کل کمپرسور با مدل یک‌بعدی و سیکل محاسبه شده است. همگرایی چهار حل تک‌ردیفی به معنی تأیید عملکرد کل کمپرسور نیست. بیشترین اختلاف بازده مربوط به R1 در ISO و برابر ۱۳٫۶۴ واحد درصد است. استقلال شبکه، سرج واقعی و تأیید عمر مجاز همچنان نیاز به بررسی دارند.

## دریافت فایل‌ها

برای مطالعه، روی فایل PDF یا ZIP بالا کلیک کنید و Download raw file را بزنید. برای تحلیل یک روتور از جدول همان روتور استفاده کنید. برای سه نتیجهٔ بزرگ Rotor 37، [راهنمای دانلود انتخابی](../Archives/) را بخوانید.

## بازسازی بستهٔ کامل ۱۶۲۸ فایلی

برای جلوگیری از ارسال دوبارهٔ چند گیگابایت، [فهرست فایل‌ها](manifest.csv) محل هر فایل و SHA-256 آن را ثبت می‌کند. ۱۰۰۴ فایل مستقیم و ۶۲۴ فایل از ۱۲ آرشیو پیشین خوانده می‌شوند. نسخه‌های اصلی دو راهنمای محلی در Original برای بازسازی دقیق حفظ شده‌اند. [اثر انگشت بستهٔ اصلی](M701JAC-Final.sha256) نیز موجود است.

با Python 3.11 یا جدیدتر و Git، فرمان‌های زیر را در یک مسیر کوتاه و تازه اجرا کنید. دریافت کامل شاخه شامل نسخه‌های تاریخی حجیم هم می‌شود. پس از دریافت، برای بازسازی حدود ۶ گیگابایت فضای آزاد اضافی در نظر بگیرید.

    git clone --depth 1 --single-branch --branch final-organized-1 -c core.autocrlf=false -c core.longpaths=true https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor.git M701
    cd M701
    python Final-Organized-1/Final-4-Update/Delivery/rebuild.py

خروجی M701JAC-Final.zip در پوشهٔ جاری ساخته می‌شود. برنامه فایل موجود را بازنویسی نمی‌کند. ابتدا قطعه‌ها و سپس اندازه و هش تک‌تک فایل‌ها را کنترل می‌کند. اگر کتابخانهٔ فشرده‌سازی بایت‌های متفاوتی تولید کند، محتوای استخراج‌شده را دوباره کنترل می‌کند. برای مطالعه از Results5/Report.pdf شروع کنید.
