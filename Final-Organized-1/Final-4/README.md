# Final-4

- [ورودی ضخامت و لقی](inputs/blade_thickness.csv)، [کنترل هندسه](results/geometry.csv)، [لقی ۱۲۰ حالت](results/all_clearances.csv) و [عملکرد چهار نقطه](results/performance_summary.csv).
- [مدل میان‌خط](meanline/run.py)، [مولد STEP](geometry.py) و [مونتاژ پره‌ها](assembly.py).
- [خطوط دور ثابت میان‌خط](results/speedlines.csv)، [حدهای مدل](results/map_limits.csv)، [مقایسه 74A](results/NASA74A.csv) و [حساسیت جنس دیسک](results/disc_sensitivity.csv).
- [لاگ‌های Mechanical پایه و آزمایشی](../ANSYS/Mechanical). این مودها به هندسه همان اجرا تعلق دارند. مدل پایه و گزینه‌های آزمایشی در پروژه‌های مجزا بایگانی شده‌اند.
- [جدول‌های مرزی CFD و TurboGrid](cfd). گزارش اجرای Rotor 37 در [پوشه ANSYS](../ANSYS/Rotor37/02-CFX/README.md) است.

در مدل پایا حداقل لقی ۰٫۶۰۴ میلی‌متر است. خطوط دور ثابت تخمینی‌اند و حد DF شاخص آزمایش‌نشده است. اجرای آزمایشی اصلاح ضخامت جداگانه انجام شد و هنوز یک کالیبراسیون نهایی برای مجموعه کامل گزینه‌های آزمایشی ثبت نشده است.

فایل‌های متنی منتخب در GitHub مرورپذیرند. مجموعه‌های باینری STEP و Workbench که به انتقال حجیم نیاز دارند در بسته محلی نگهداری می‌شوند.
