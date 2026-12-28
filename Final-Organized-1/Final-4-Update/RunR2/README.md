# R2 | فایل‌های ANSYS 2024 R2

[بازگشت به گزارش](../Results5/) · [شرایط مرزی واقعی و هدف](../Results5/boundary_check.csv) · [باقیمانده‌های هر تکرار](../Results5/residuals.csv)

فایل wbpj را همراه پوشهٔ وابستهٔ آن دریافت کنید. برای دیدن نتیجه، فایل res را مستقیماً در CFD-Post باز کنید. حل با CFX-Solver مستقل اجرا شد و وضعیت سلول Solution در Workbench معیار پایان حل نیست.

| محیط | پروژه | هندسه | شبکه | تنظیمات | ورودی حل | نتیجه | تکرارها | اعداد |
|---|---|---|---|---|---|---|---|---|
|ISO|[Workbench](iso/Fixed/R2.wbpj)|[STEP](iso/passage.stp)|[مش](iso/mesh_log.txt)|[CCL](iso/correct.ccl)|[DEF](iso/rotor.def)|[RES](iso/rotor_001.res)|[OUT](iso/rotor_001.out)|[CSV](iso/summary.csv)|
|تهران گرم|[Workbench](tehran_hot/Fixed/R2.wbpj)|[STEP](tehran_hot/passage.stp)|[مش](tehran_hot/mesh_log.txt)|[CCL](tehran_hot/correct.ccl)|[DEF](tehran_hot/rotor.def)|[RES](tehran_hot/rotor_001.res)|[OUT](tehran_hot/rotor_001.out)|[CSV](tehran_hot/summary.csv)|

در هر دو محیط پروژهٔ اصلاحی در Fixed قرار دارد. در فایل correct.ccl سطوح PER1 و PER2 جدا هستند. لاگ‌های case_001.out و repair.log سابقهٔ خطا را ثبت می‌کنند. برای بازبینی ذخیرهٔ موفق پروژه [گزارش نهایی](fixed.log) و [ژورنال](fixed.wbjn) را ببینید. ژورنال‌های اصلاحی به نسخهٔ قبلی پروژه متکی‌اند. برای اجرای حل از rotor.def و init.ccl استفاده کنید.

برای بازسازی در پوشهٔ دیگر، مسیرهای مطلق محلی را در ژورنال و فرمان استخراج اصلاح کنید. فایل field.csv میدان گره‌ای و raw.csv خروجی خام میانگین‌گیری را نگه می‌دارد.
