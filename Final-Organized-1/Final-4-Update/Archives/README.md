# راهنمای دانلود انتخابی ANSYS

[بازگشت](../) · [فهرست محتوا و SHA-256 فایل‌ها](../inventory.csv)

نام پوشه را از جدول انتخاب کنید. برای دریافت دستی همهٔ قطعه‌های شماره‌دار همان پوشه و parts.csv آن را کنار هم بگذارید. [restore.py](restore.py) یک سطح بالاتر قرار می‌گیرد. دستور آخر را با Python 3.11 یا جدیدتر اجرا کنید. برای دریافت از Git در پوشهٔ تازه، مثال زیر فقط بستهٔ فشار ۱۲۵ را انتخاب می‌کند.

    git clone --filter=blob:none --depth 1 --sparse -b final-organized-1 https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor.git M701
    cd M701
    git sparse-checkout set Final-Organized-1/Final-4-Update/Archives/r125_006
    cd Final-Organized-1/Final-4-Update/Archives
    python restore.py r125_006

نام بسته را در دو دستور مربوط جایگزین کنید. ZIP بازیابی‌شده شامل مسیر نسبی Run37 یا Study37 است. آن را در ریشهٔ Final-4-Update استخراج کنید. برای باز کردن پروژه، wbpj و پوشهٔ هم‌نام _files را کنار هم نگه دارید. مسیرهای ویندوز در ژورنال‌ها باید با رایانهٔ مقصد تطبیق یابند.

| بسته | کاربرد |
|---|---|
| [r125_006](r125_006/) · [p138_001](p138_001/) · [p146_001](p146_001/) | سه نتیجهٔ همگرای فشارمحور |
| [Workbench](Workbench/) | پروژهٔ اصلاحی Rotor 37 و تعریف ۱۲۵ |
| [Definitions](Definitions/) | تعریف‌های DEF اجرای اصلی و آزمایش‌ها، همراه با CCLهای پوشهٔ Run37 استفاده شوند |
| [Fields](Fields/) | چهار میدان گره‌ای CSV |
| [Mechanical](Mechanical/) | پروژه‌های سازه‌ای R10 پیش و پس از تغییر |
| [inlet_001](inlet_001/) · [inlet_002](inlet_002/) | شروع دبی‌محور و حل همگرای دبی‌محور |
| [History](History/) | سوابق Workbench و اجرای قطع‌شده |
| [Rejected](Rejected/) | نتایج مردود برای عیب‌یابی |

ستون storage در فهرست، نام بسته یا direct برای فایل مستقیم را نشان می‌دهد. متن اصلی دو گزارش Run37 و Design7 با نام README.source.txt حفظ شده و پیوندهای README.md برای مرور در گیت‌هاب تنظیم شده‌اند. داده‌های موقت پایتون، قفل، حافظهٔ موقت و شناسهٔ پردازش‌ها جزو بسته نیستند.
