# Computer Diagnostic & Monitoring System

## متطلبات التشغيل
- Windows 10 أو Windows 11
- Python 3.10 أو أحدث
- المكتبات: customtkinter, psutil, matplotlib

## التشغيل
1. افتح مجلد المشروع في VS Code.
2. افتح Terminal داخل مجلد المشروع.
3. إذا كانت البيئة الافتراضية `venv` موجودة وثُبتت المكتبات فيها، نفّذ:
   `.env\Scripts\python.exe .\main.py`
4. أو ثبّت المتطلبات أولاً:
   `python -m pip install -r requirements.txt`

## وظائف المشروع
- مراقبة استخدام CPU وRAM وDisk بشكل دوري.
- عرض معلومات النظام والمعالج والذاكرة.
- فحوصات مبنية على حدود استخدام قابلة للتفسير.
- رسم بياني تاريخي مباشر.
- حفظ القراءات محلياً في SQLite داخل monitoring_history.db.

## ملاحظة علمية
النظام يعرض مؤشرات وتنبيهات مبنية على نسب الاستخدام، ولا يؤكد وجود عطل مادي في المكونات.
