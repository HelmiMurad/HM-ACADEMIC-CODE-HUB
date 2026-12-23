from pathlib import Path
import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
from sklearn.metrics import confusion_matrix, classification_report

BASE = Path(__file__).parent
MODEL = joblib.load(BASE / "models" / "fraud_model.joblib")
DATA = pd.read_csv(BASE / "data" / "demo_transactions.csv")
FEATURES = [c for c in DATA.columns if c != "Class"]
PRED = MODEL.predict(DATA[FEATURES])
PROB = MODEL.predict_proba(DATA[FEATURES])[:, 1]
RESULT = DATA.copy()
RESULT["Prediction"] = PRED
RESULT["Fraud probability"] = PROB

st.set_page_config(page_title="BankShield", page_icon="🛡️", layout="wide")
st.markdown("""
<style>
.stApp {background:#f3f6fb}
.hero {padding:24px 28px;border-radius:18px;background:linear-gradient(110deg,#10213d,#17618a);color:white}
.hero h1 {color:white;margin:0}.hero p {color:#dcecf8;margin:6px 0 0}
[data-testid="stMetric"] {background:white;border:1px solid #e1e8f0;padding:14px;border-radius:14px}
</style>
""", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🛡️ BankShield</h1><p>نظام ذكي لاكتشاف الاحتيال في العمليات البنكية باستخدام تعلم الآلة</p></div>', unsafe_allow_html=True)

page = st.sidebar.radio("القائمة", ["لوحة التحكم", "فحص عملية جديدة", "سجل العمليات", "التقارير", "عن المشروع"])
if page == "لوحة التحكم":
    st.subheader("لوحة المؤشرات")
    a,b,c,d = st.columns(4)
    a.metric("إجمالي العمليات", f"{len(DATA):,}")
    b.metric("عمليات سليمة متوقعة", f"{(PRED==0).sum():,}")
    c.metric("عمليات احتيال متوقعة", f"{(PRED==1).sum():,}")
    d.metric("مطابقة التوقعات للوسوم", f"{(PRED==DATA.Class).mean()*100:.1f}%")
    x,y = st.columns(2)
    with x:
        counts = pd.DataFrame({"الحالة":["سليمة","احتيال"],"العدد":[int((PRED==0).sum()),int((PRED==1).sum())]})
        st.plotly_chart(px.pie(counts,names="الحالة",values="العدد",hole=.5,title="توزيع نتائج النموذج"),use_container_width=True)
    with y:
        st.plotly_chart(px.histogram(RESULT,x="Fraud probability",nbins=30,title="توزيع احتمالية الاحتيال"),use_container_width=True)
    st.caption("بيانات هذه النسخة تجريبية اصطناعية وليست سجلات بنكية حقيقية.")
elif page == "فحص عملية جديدة":
    st.subheader("تحليل معاملة")
    st.write("أدخل قيماً تجريبية للخصائص ثم اضغط تحليل العملية.")
    with st.form("check"):
        vals = {}
        cols = st.columns(3)
        for i,f in enumerate(FEATURES):
            with cols[i%3]:
                vals[f] = st.number_input(f, value=float(DATA[f].median()), format="%.5f")
        go = st.form_submit_button("تحليل العملية", type="primary")
    if go:
        row = pd.DataFrame([vals],columns=FEATURES)
        p = int(MODEL.predict(row)[0])
        probability = float(MODEL.predict_proba(row)[0,1])
        if p:
            st.error(f"تحذير: تصنيف النموذج احتيال — الاحتمالية {probability:.1%}")
        else:
            st.success(f"تصنيف النموذج: سليمة — احتمالية الاحتيال {probability:.1%}")
        st.info("النتيجة تعليمية ومساعدة، ولا تمثل قراراً مصرفياً نهائياً.")
elif page == "سجل العمليات":
    st.subheader("سجل العمليات")
    choice = st.selectbox("تصفية النتائج",["الكل","سليمة","احتيال"])
    shown = RESULT if choice=="الكل" else RESULT[RESULT.Prediction==(0 if choice=="سليمة" else 1)]
    st.dataframe(shown.head(1000),use_container_width=True,hide_index=True)
    st.download_button("تنزيل النتائج CSV",shown.to_csv(index=False).encode("utf-8-sig"),"bankshield_results.csv","text/csv")
elif page == "التقارير":
    st.subheader("تقرير تقييم النموذج")
    cm = confusion_matrix(DATA.Class,PRED,labels=[0,1])
    st.dataframe(pd.DataFrame(cm,index=["الحقيقة: سليم","الحقيقة: احتيال"],columns=["توقع: سليم","توقع: احتيال"]))
    st.code(classification_report(DATA.Class,PRED,target_names=["سليم","احتيال"],zero_division=0))
    st.download_button("تنزيل التقرير CSV",RESULT.to_csv(index=False).encode("utf-8-sig"),"bankshield_report.csv","text/csv")
else:
    st.subheader("عن المشروع")
    st.markdown("""
**اسم المشروع:** نظام ذكي لاكتشاف الاحتيال في العمليات البنكية  
**لغة البرمجة:** Python  
**المكتبات:** Pandas و Scikit-learn و Streamlit و Plotly و Joblib.

**مراحل العمل:**
1. تحميل بيانات المعاملات وتجهيز الخصائص.
2. تقسيم البيانات إلى تدريب واختبار.
3. تدريب Random Forest مع مراعاة عدم توازن الفئات.
4. فحص المعاملات والتنبؤ بسليم أو احتيال.
5. عرض المؤشرات والرسوم والتقارير.

**ملاحظة علمية:** النسخة المرفقة تحتوي بيانات اصطناعية للعرض والتشغيل. لم يتم تضمين بيانات البطاقات الأصلية ذات 284,807 سجلاً، لذلك لا يصح وصف نتائج هذه النسخة بأنها ناتجة عن بيانات بنكية حقيقية. يمكن استبدال ملف البيانات بملف `creditcard.csv` الأصلي ثم إعادة التدريب.
""")
