# BankShield — مشروع كشف الاحتيال البنكي بلغة Python

## التشغيل على Windows 10/11
1. ثبّت Python 3.10 أو أحدث مع تفعيل Add Python to PATH.
2. فك ضغط الملف.
3. افتح مجلد `BankShield_Python_Project`.
4. اضغط مرتين على `run_windows.bat`.
5. انتظر تثبيت المكتبات وفتح المتصفح. إن لم يفتح تلقائياً اكتب: `http://localhost:8501`

## التشغيل اليدوي
```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
python make_demo_data.py
python train_model.py
streamlit run app.py
```

## البيانات الأصلية 284,807
للتدريب على مجموعة Credit Card Fraud Detection الأصلية، احصل على ملف `creditcard.csv` من مصدره الأكاديمي/المتاح لديك، ثم ضعه داخل مجلد `data` بجانب `demo_transactions.csv` وأعد تشغيل:
```bash
python train_model.py
```
سيختار السكربت `creditcard.csv` تلقائياً إذا كان موجوداً.

## محتويات المشروع
- `app.py`: واجهة عربية ولوحة تحكم ورسوم بيانية وفحص معاملة وسجل وتقارير.
- `train_model.py`: تدريب وتقييم نموذج Random Forest.
- `make_demo_data.py`: إنشاء بيانات اصطناعية للعرض.
- `data/demo_transactions.csv`: بيانات عرض مرفقة.
- `models/fraud_model.joblib`: النموذج المدرّب للبيانات التجريبية.

## تنبيه
البيانات المرفقة اصطناعية وليست 284,807 معاملة حقيقية. لا تستخدم هذا النموذج لاتخاذ قرارات مالية فعلية. في بيانات الاحتيال غير المتوازنة يجب النظر إلى Precision وRecall وF1 وAverage Precision، وليس Accuracy وحدها.
