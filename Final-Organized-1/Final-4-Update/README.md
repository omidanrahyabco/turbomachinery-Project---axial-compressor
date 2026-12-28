# فاینال مرتب‌شده ۱ | نتایج تکمیلی Final-4

**[راهنمای تحویل نهایی](Delivery/)** · [گزارش](Results5/Report.pdf) · [کاتالوگ](Results5/Catalogue.pdf) · [آزمون مجازی](Results5/Virtual-Test.pdf) · [مسیر معادلات](Results5/Equations.pdf)

[حل‌های R1](RunR1/) و [حل‌های R2](RunR2/) شامل پروژهٔ Workbench، مش، تعریف حل، نتیجهٔ CFX و داده‌های پس‌پردازش‌اند. [جدول اختلاف و نشانه‌های شوک](Results5/) و [فهرست کارهای باز](Results5/Status.md) را ببینید.

[مسیر از ابتدای پروژه](../) · [فهرست ۹۲۷ فایل مرحلهٔ قبلی](inventory.csv) · [دریافت فایل‌های بزرگ](Archives/)

## ۱. حل واقعی Rotor 37

مش WB37E پس از رفع خطای راه‌اندازی در سه فشار خروجی حل شد. [گزارش حل](Run37/) شامل روش، آزمون‌های ناموفق و روش استخراج نتایج است. [مقایسه با NASA و Meanline](Run37/comparison.csv) را در دبی تصحیح‌شده بخوانید. سطر نخست آزمون دبی‌محور است.

| فشار خروجی | نسبت فشار | بازده | خطای جرم | گزارش حل | فایل نتیجه |
|---|---:|---:|---:|---|---|
| ۱۲۵ kPa | 1.9090 | 84.28% | 0.01147% | [۷۷ تکرار](Run37/r125_006.out) | [RES](Archives/r125_006/) |
| ۱۳۸ kPa | 2.0741 | 87.99% | 0.01139% | [۱۵۴ تکرار](Run37/p138_001.out) | [RES](Archives/p138_001/) |
| ۱۴۶ kPa | 2.1928 | 88.50% | 0.00651% | [۱۶۳ تکرار](Run37/p146_001.out) | [RES](Archives/p146_001/) |

[باقیمانده‌ها](Run37/residuals.csv) · [تخمین شوک](Run37/shock_candidates.csv) · [Workbench](Archives/Workbench/) · [میدان‌ها](Archives/Fields/)

## ۲. اصلاح ضخامت‌ها و مدل هفت روتور

[مطالعهٔ میانی شش روتور](Study37/) به [تحلیل پایهٔ R10](Study37/Mechanical/results/) و [آزمایش تغییر ضخامت R10](Study37/Trial/results/) منتهی شد. [مدل هفت روتور](Design7/) نسخهٔ جدید محاسبات است. Design7 نام مجموعهٔ هفت روتور است و به شمارهٔ فاز اشاره ندارد.

- [کاتالوگ و مقایسه](Design7/catalogue.md) و [مسیر عددگذاری و آزمون مجازی](Design7/calculations.md)
- [۳۱ ردیف در چهار محیط](Design7/results/stage_trace.csv) و [نتایج با ضرایب قبلی و جدید](Design7/results/forward.csv)
- [مدل‌های STEP](Design7/CAD/) و [ورودی‌های CFD و TurboGrid](Design7/cfd/)
- [لقی‌ها](Design7/results/clearance_summary.csv)، [نقشه](Design7/results/speedlines.csv) و [تحلیل حساسیت](Design7/results/matched.csv)
- [تنش و خستگی تقریبی دیسک](Design7/results/disc_screen.csv)، [فرکانس‌ها](Design7/results/modal_comparison.csv) و [قطرهای گرهی](Design7/results/orders_ND.csv)

## ۳. محدودهٔ اعتبار

حل CFD برای سه فشار Rotor 37 و دو روتور مستقل R1 و R2 در ISO و تهران گرم انجام شد. عملکرد کل ۱۵ طبقه از مدل یک‌بعدی و سیکل به دست آمد. استقلال شبکه، تحلیل تقارن دوری کامل، تأیید عمر دیسک و اندازه‌گیری سرج همچنان باز است. گزارش آزمون مجازی بر پایهٔ دامنهٔ عمومی ISO 5389 تنظیم شده است.
