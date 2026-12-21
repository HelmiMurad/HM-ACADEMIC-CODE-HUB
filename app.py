# -*- coding: utf-8 -*-
"""Expert AI System Pro - Unified expert systems and machine-learning dashboard."""
from pathlib import Path
from datetime import datetime
import sqlite3
import json

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from expert_knowledge import KNOWLEDGE_BASE

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "expert_ai_history.db"
STUDY_PATH = APP_DIR / "study.csv"

st.set_page_config(page_title="Expert AI System Pro", page_icon="🧠", layout="wide",
                   initial_sidebar_state="expanded")

# ----------------------------- Theme and layout -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'Cairo',sans-serif;}
[data-testid="stAppViewContainer"] {background:#f4f7fb;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#101d36,#172c50); color:white;}
[data-testid="stSidebar"] * {color:white !important;}
.block-container {padding-top:1.5rem; padding-bottom:3rem; max-width:1500px;}
.hero {background:linear-gradient(120deg,#10213f,#1d4e89 70%,#2874a6);padding:28px 32px;border-radius:22px;color:white;margin-bottom:22px;box-shadow:0 12px 35px #12294a22;}
.hero h1 {font-size:2.1rem;font-weight:800;margin:0;color:white;}
.hero p {color:#d8e9ff;margin:6px 0 0;font-size:1rem;}
.metric-card {background:white;border:1px solid #e7edf5;border-radius:18px;padding:18px 20px;box-shadow:0 5px 18px #193b6410;}
.section-title {font-weight:800;font-size:1.25rem;color:#183153;margin:8px 0 14px;}
.small-muted {color:#718096;font-size:.9rem;}
.stButton>button {border-radius:12px;font-weight:700;}
div[data-testid="stMetric"] {background:white;border:1px solid #e8eef5;padding:15px;border-radius:16px;}
div[data-testid="stAlert"] {border-radius:14px;}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

# ----------------------------- Persistence ----------------------------------
def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS history(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL, module TEXT NOT NULL,
            symptoms TEXT NOT NULL, diagnosis TEXT NOT NULL,
            confidence REAL NOT NULL, explanation TEXT NOT NULL)""")
init_db()

def save_history(module, symptoms, diagnosis, confidence, explanation):
    with sqlite3.connect(DB_PATH) as con:
        con.execute("INSERT INTO history(created_at,module,symptoms,diagnosis,confidence,explanation) VALUES(?,?,?,?,?,?)",
                    (datetime.now().strftime("%Y-%m-%d %H:%M"), module,
                     json.dumps(symptoms, ensure_ascii=False), diagnosis,
                     float(confidence), explanation))

def get_history():
    with sqlite3.connect(DB_PATH) as con:
        return pd.read_sql_query("SELECT * FROM history ORDER BY id DESC", con)

def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def label_map(module):
    return dict(KNOWLEDGE_BASE[module]["facts"])

def run_inference(module, selected):
    """Forward chaining: repeatedly fire rules whose conditions are all known facts."""
    rules = KNOWLEDGE_BASE[module]["rules"]
    known = set(selected)
    fired, seen = [], set()
    changed = True
    while changed:
        changed = False
        for rule in rules:
            rid = rule.get("id", str(id(rule)))
            if rid in seen:
                continue
            if all(condition in known for condition in rule.get("conditions", [])):
                seen.add(rid)
                known.add(rule["result"])
                fired.append(rule)
                changed = True
    # Prefer terminal conclusions (results that are not used as a condition later).
    used_as_condition = {c for r in rules for c in r.get("conditions", [])}
    terminal = [r for r in fired if r["result"] not in used_as_condition]
    chosen = terminal or fired
    return chosen, fired

# ----------------------------- Sidebar --------------------------------------
with st.sidebar:
    st.markdown("## 🧠 Expert AI Pro")
    st.caption("منصة الأنظمة الخبيرة وتعلّم الآلة")
    page = st.radio("القائمة الرئيسية", [
        "الرئيسية", "تشخيص خبير", "قاعدة المعرفة", "تعلم الآلة", "سجل التشخيص", "عن المشروع"
    ])
    st.divider()
    st.caption("الإصدار 2.0 • Python + Streamlit")
    st.caption("واجهة تعليمية باللغة العربية")

# ----------------------------- Home -----------------------------------------
if page == "الرئيسية":
    hero("نظام الذكاء الاصطناعي الخبير", "منصة موحّدة لتشخيص الأعطال وتحليل البيانات وتعلّم الآلة")
    history = get_history()
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("مجالات التشخيص", "3", "سيارات • كمبيوتر • شبكات")
    c2.metric("قواعد المعرفة", sum(len(v["rules"]) for v in KNOWLEDGE_BASE.values()), "قاعدة استدلال")
    c3.metric("الحقائق والأعراض", sum(len(v["facts"]) for v in KNOWLEDGE_BASE.values()), "عرض قابل للاختيار")
    c4.metric("عمليات التشخيص", len(history), "محفوظة محلياً")
    st.markdown('<div class="section-title">وحدات النظام</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    modules = [("🚗","تشخيص السيارات","تحليل أعراض المحرك والبطارية والتبريد والفرامل."),
               ("💻","تشخيص الكمبيوتر","تحليل البطء والطاقة والحرارة والذاكرة."),
               ("🌐","تشخيص الشبكات","فحص الاتصال والراوتر ومشكلات الشبكة.")]
    for col,(ico,title,desc) in zip(cols,modules):
        with col:
            st.markdown(f'<div class="metric-card"><h2>{ico}</h2><h3>{title}</h3><p>{desc}</p></div>',unsafe_allow_html=True)
    st.markdown("### كيف يعمل النظام؟")
    steps = st.columns(4)
    for col,(n,t) in zip(steps,[("01","اختيار المجال"),("02","تحديد الأعراض"),("03","محرك الاستدلال"),("04","النتيجة والتفسير")]):
        col.info(f"**{n}**  \n{t}")
    st.info("يمكنك بدء التشخيص من القائمة الجانبية. النتائج تعليمية ومساعدة أولية وليست بديلاً عن فحص المختص.")

# ----------------------------- Expert diagnosis -----------------------------
elif page == "تشخيص خبير":
    hero("مركز التشخيص الذكي", "اختر مجالاً وحدد الأعراض ليحلل محرك الاستدلال القواعد المناسبة.")
    module_key = st.selectbox("مجال التشخيص", list(KNOWLEDGE_BASE.keys()),
                              format_func=lambda k: KNOWLEDGE_BASE[k]["name"])
    module = KNOWLEDGE_BASE[module_key]
    labels = label_map(module_key)
    st.markdown(f"### {module['icon']} {module['name']}")
    selected_labels = st.multiselect("حدد كل الأعراض أو الحقائق التي تنطبق:",
                                     options=list(labels.keys()),
                                     format_func=lambda x: labels[x])
    a,b = st.columns([1,3])
    run = a.button("🔎 ابدأ التشخيص", type="primary", use_container_width=True)
    b.caption("يمكن اختيار أكثر من عرض. لا تختر عرضاً غير متأكد منه.")
    if run:
        if not selected_labels:
            st.warning("حدد عرضاً واحداً على الأقل قبل بدء التشخيص.")
        else:
            conclusions, fired = run_inference(module_key, selected_labels)
            if not fired:
                st.warning("لم تتطابق الأعراض المختارة مع قاعدة مكتملة. جرّب إضافة أعراض أخرى أو راجع قاعدة المعرفة.")
                save_history(module["name"], [labels[x] for x in selected_labels],
                             "لا يوجد استنتاج مؤكد", 0.0, "لم تنطبق شروط أي قاعدة.")
            else:
                st.success(f"اكتمل التحليل: تم تفعيل {len(fired)} قاعدة.")
                for idx, rule in enumerate(conclusions,1):
                    confidence = float(rule.get("confidence",0.75))
                    st.markdown(f"#### النتيجة {idx}: {rule.get('name',rule['result'])}")
                    m1,m2 = st.columns([1,3])
                    m1.metric("درجة الثقة",f"{confidence:.0%}")
                    m2.progress(max(0,min(100,int(confidence*100))))
                    st.write(rule.get("explanation","تم الوصول إلى النتيجة بواسطة محرك الاستدلال."))
                    st.caption(f"القاعدة المستخدمة: {rule.get('id','—')} • النتيجة الداخلية: {rule['result']}")
                    save_history(module["name"], [labels[x] for x in selected_labels],
                                 rule.get("name",rule["result"]), confidence,
                                 rule.get("explanation",""))
                with st.expander("عرض تسلسل الاستدلال"):
                    for rule in fired:
                        st.write(f"**{rule.get('id','قاعدة')}** — {rule.get('name',rule['result'])}")
                        st.caption(rule.get("explanation",""))
                st.warning("تنبيه: تشخيص السيارات خصوصاً الفرامل وارتفاع الحرارة يحتاج فحص فني مختص. لا تعتمد على نتيجة البرنامج وحدها.")

# ----------------------------- Knowledge base ------------------------------
elif page == "قاعدة المعرفة":
    hero("قاعدة المعرفة", "استعراض الحقائق والقواعد التي يستخدمها النظام الخبير.")
    chosen = st.selectbox("اختر قاعدة المعرفة",list(KNOWLEDGE_BASE.keys()),
                          format_func=lambda k: KNOWLEDGE_BASE[k]["name"])
    kb = KNOWLEDGE_BASE[chosen]
    left,right = st.columns(2)
    with left:
        st.subheader("الحقائق والأعراض")
        st.dataframe(pd.DataFrame(kb["facts"],columns=["المعرّف","الوصف"]),use_container_width=True,hide_index=True)
    with right:
        st.subheader("قواعد الإنتاج")
        rows=[]
        for r in kb["rules"]:
            rows.append({"رقم القاعدة":r.get("id"),"الشروط":" + ".join(r["conditions"]),
                         "النتيجة":r.get("name",r["result"]),"الثقة":f'{r.get("confidence",0):.0%}'})
        st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
    st.markdown("### إحصائية القواعد")
    fig=px.bar(pd.DataFrame({"القاعدة":[r.get("id") for r in kb["rules"]],
                             "الثقة":[r.get("confidence",0) for r in kb["rules"]]}),
               x="القاعدة",y="الثقة",title="مستوى الثقة لكل قاعدة",range_y=[0,1],text_auto=".0%")
    st.plotly_chart(fig,use_container_width=True)

# ----------------------------- Machine learning ----------------------------
elif page == "تعلم الآلة":
    hero("مختبر تعلّم الآلة", "تجارب تفاعلية في الانحدار الخطي والتصنيف باستخدام KNN.")
    tab1,tab2=st.tabs(["📈 الانحدار الخطي","🌸 تصنيف الزهور (KNN)"])
    with tab1:
        st.subheader("توقع الدرجة حسب ساعات المذاكرة")
        if STUDY_PATH.exists():
            data=pd.read_csv(STUDY_PATH)
        else:
            data=pd.DataFrame({"hours":[1,2,2.5,3,4,4.5,5,6,6.5,7,8,9],
                               "grade":[35,42,50,48,58,62,66,70,78,77,86,90]})
        from sklearn.linear_model import LinearRegression
        model=LinearRegression().fit(data[["hours"]],data["grade"])
        hours=st.slider("عدد ساعات المذاكرة",1.0,10.0,5.0,0.5)
        prediction=float(model.predict(pd.DataFrame({"hours":[hours]}))[0])
        x1,x2,x3=st.columns(3)
        x1.metric("الدرجة المتوقعة",f"{prediction:.1f}")
        x2.metric("ميل الخط",f"{model.coef_[0]:.2f}")
        x3.metric("عدد سجلات التدريب",len(data))
        line_x=pd.DataFrame({"hours":sorted(data["hours"].tolist()+[hours])})
        line_y=model.predict(line_x)
        fig=px.scatter(data,x="hours",y="grade",title="العلاقة بين ساعات المذاكرة والدرجة",
                       labels={"hours":"ساعات المذاكرة","grade":"الدرجة"})
        fig.add_scatter(x=line_x["hours"],y=line_y,mode="lines",name="خط النموذج")
        fig.add_scatter(x=[hours],y=[prediction],mode="markers",name="التوقع الحالي",
                        marker=dict(size=15,symbol="star"))
        st.plotly_chart(fig,use_container_width=True)
        st.caption("البيانات المرفقة مثال تعليمي، والتوقع ليس ضماناً لدرجة فعلية.")
    with tab2:
        st.subheader("توقع نوع زهرة Iris")
        iris=load_iris()
        X=iris.data[:,2:4]; y=iris.target
        X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.30,random_state=42,stratify=y)
        k=st.slider("عدد الجيران K",1,15,5)
        clf=KNeighborsClassifier(n_neighbors=k).fit(X_train,y_train)
        y_pred=clf.predict(X_test)
        accuracy=accuracy_score(y_test,y_pred)
        a,b=st.columns(2)
        petal_len=a.slider("طول البتلة (سم)",1.0,7.0,4.0,.1)
        petal_wid=b.slider("عرض البتلة (سم)",.1,2.5,1.3,.1)
        pred=int(clf.predict([[petal_len,petal_wid]])[0])
        st.success(f"النوع المتوقع: **{iris.target_names[pred]}**")
        st.metric("دقة النموذج على بيانات الاختبار",f"{accuracy:.1%}")
        chart=px.scatter(x=X_train[:,0],y=X_train[:,1],color=[iris.target_names[i] for i in y_train],
                         labels={"x":"طول البتلة","y":"عرض البتلة"},title="بيانات التدريب وموقع العينة الجديدة")
        chart.add_scatter(x=[petal_len],y=[petal_wid],mode="markers",name="العينة الجديدة",
                          marker=dict(size=17,symbol="star",line=dict(width=2)))
        st.plotly_chart(chart,use_container_width=True)
        cm=confusion_matrix(y_test,y_pred)
        cmfig=px.imshow(cm,text_auto=True,x=iris.target_names,y=iris.target_names,
                        labels={"x":"التوقع","y":"الحقيقة"},title="مصفوفة الالتباس")
        st.plotly_chart(cmfig,use_container_width=True)
        with st.expander("تقرير تقييم النموذج"):
            st.text(classification_report(y_test,y_pred,target_names=iris.target_names))

# ----------------------------- History --------------------------------------
elif page == "سجل التشخيص":
    hero("سجل العمليات", "كل تشخيص يتم حفظه محلياً في قاعدة بيانات SQLite.")
    history=get_history()
    if history.empty:
        st.info("لا توجد عمليات محفوظة حتى الآن. نفّذ تشخيصاً أولاً.")
    else:
        a,b=st.columns(2)
        a.metric("إجمالي العمليات",len(history))
        b.metric("متوسط الثقة",f"{history['confidence'].mean():.0%}")
        st.dataframe(history[["created_at","module","diagnosis","confidence","explanation"]],
                     use_container_width=True,hide_index=True)
        chart=px.histogram(history,x="module",color="module",title="عدد التشخيصات حسب المجال")
        st.plotly_chart(chart,use_container_width=True)
        csv=history.to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ تنزيل السجل بصيغة CSV",csv,"expert_ai_history.csv","text/csv")
        if st.button("🗑️ مسح السجل بالكامل"):
            with sqlite3.connect(DB_PATH) as con: con.execute("DELETE FROM history")
            st.success("تم مسح السجل.")
            st.rerun()

# ----------------------------- About ----------------------------------------
elif page == "عن المشروع":
    hero("عن النظام", "مشروع تطبيقي يجمع الأنظمة الخبيرة ومبادئ تعلّم الآلة في واجهة واحدة.")
    st.markdown("""
    ### المكونات التقنية
    - **Python:** لغة البرمجة الأساسية.
    - **Streamlit:** بناء الواجهة التفاعلية.
    - **محرك الاستدلال:** تطبيق الاستدلال الأمامي Forward Chaining.
    - **قاعدة المعرفة:** حقائق وقواعد إنتاج للسيارات والكمبيوتر والشبكات.
    - **Scikit-learn:** تدريب نماذج الانحدار الخطي وK-Nearest Neighbors.
    - **Plotly:** الرسومات البيانية التفاعلية.
    - **SQLite:** حفظ سجل التشخيص على الجهاز.

    ### آلية عمل النظام الخبير
    1. يستقبل الأعراض التي يحددها المستخدم.
    2. يحولها إلى حقائق داخل قاعدة المعرفة.
    3. يقارن محرك الاستدلال الحقائق بشروط القواعد.
    4. يضيف النتائج الوسيطة ويكرر الفحص حتى لا تبقى قواعد جديدة قابلة للتفعيل.
    5. يعرض الاستنتاجات ودرجة الثقة وشرح القاعدة.

    ### ملاحظة علمية
    درجات الثقة في قواعد التشخيص قيم محددة داخل قاعدة المعرفة لأغراض تعليمية، وليست احتمالات طبية أو فنية محسوبة من بيانات واقعية.
    """)
    st.info("اسم المشروع: Expert AI System Pro | الإصدار: 2.0")
