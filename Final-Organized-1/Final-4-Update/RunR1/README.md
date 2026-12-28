# R1 | فایل‌های ANSYS 2024 R2

[بازگشت به گزارش](../Results5/) · [شرایط مرزی واقعی و هدف](../Results5/boundary_check.csv) · [باقیمانده‌های هر تکرار](../Results5/residuals.csv)

فایل wbpj را همراه پوشهٔ وابستهٔ آن دریافت کنید. برای دیدن نتیجه، فایل res را مستقیماً در CFD-Post باز کنید. حل با CFX-Solver مستقل اجرا شد و وضعیت سلول Solution در Workbench معیار پایان حل نیست.

| محیط | پروژه | هندسه | شبکه | تنظیمات | ورودی حل | نتیجه | تکرارها | اعداد |
|---|---|---|---|---|---|---|---|---|
|ISO|[Workbench](iso/R1.wbpj)|[STEP](iso/passage.stp)|[مش](iso/mesh_log.txt)|[CCL](iso/input.ccl)|[DEF](iso/case.def)|[RES](iso/case_001.res)|[OUT](iso/case_001.out)|[CSV](iso/summary.csv)|
|تهران گرم|[Workbench](tehran_hot/R1.wbpj)|[STEP](tehran_hot/passage.stp)|[مش](tehran_hot/mesh_log.txt)|[CCL](tehran_hot/input.ccl)|[DEF](tehran_hot/case.def)|[RES](tehran_hot/case_001.res)|[OUT](tehran_hot/case_001.out)|[CSV](tehran_hot/summary.csv)|

برای بازسازی در پوشهٔ دیگر، مسیرهای مطلق محلی را در ژورنال و فرمان استخراج اصلاح کنید. فایل field.csv میدان گره‌ای و raw.csv خروجی خام میانگین‌گیری را نگه می‌دارد.
