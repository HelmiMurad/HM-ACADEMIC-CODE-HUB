import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

st.set_page_config(page_title="درع الشبكة | اكتشاف الهكر والتنبؤ بالاختراق", layout="wide")

np.random.seed(42)
rows = []
def make(label, n, dur, byt, pkt, fail, ports, rate):
    for _ in range(n):
        rows.append({
            "مدة الاتصال": max(0, np.random.normal(*dur)),
            "حجم البيانات": max(0, np.random.normal(*byt)),
            "عدد الحزم": max(1, np.random.normal(*pkt)),
            "محاولات دخول فاشلة": max(0, np.random.normal(*fail)),
            "منافذ مختلفة": max(1, np.random.normal(*ports)),
            "طلبات بالثانية": max(0, np.random.normal(*rate)),
            "النوع": label})

make("طبيعي",       800, (30,15),  (5000,2000),  (50,20),   (0.2,0.5), (1,0.5), (5,3))
make("DDoS",        400, (2,1),    (800,300),    (500,150), (0,0.3),   (1,0.5), (300,80))
make("Brute Force", 400, (60,20),  (1000,400),   (80,25),   (40,12),   (1,0.5), (20,7))
make("Port Scan",   400, (5,2),    (300,120),    (200,60),  (0,0.3),   (80,25), (100,30))
make("Malware",     400, (120,40), (90000,25000),(300,90),  (1,1),     (2,1),   (15,6))

df = pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)
X, y = df.drop("النوع", axis=1), df["النوع"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

models = {
    "Random Forest": RandomForestClassifier(n_estimators=300, random_state=42),
    "Logistic Regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "SVM": make_pipeline(StandardScaler(), SVC(probability=True)),
}
results = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    results[name] = accuracy_score(y_test, model.predict(X_test))
best_name = max(results, key=results.get)
best, forest = models[best_name], models["Random Forest"]

scaler = StandardScaler().fit(X_train[y_train == "طبيعي"])
anomaly = IsolationForest(contamination=0.05, random_state=42)
anomaly.fit(scaler.transform(X_train[y_train == "طبيعي"]))

severity = {"طبيعي": 0, "Port Scan": 40, "Brute Force": 65,
            "Malware": 85, "DDoS": 90, "هجوم مجهول Zero-Day": 100}
stage = {
    "طبيعي": "لا تهديد",
    "Port Scan": "إنذار مبكر: الهكر في مرحلة الاستطلاع، يفحص المنافذ يدور ثغرة قبل الاختراق",
    "Brute Force": "إنذار مبكر: الهكر يحاول يدخل، يخمن كلمات المرور قبل ما ينجح",
    "DDoS": "هجوم جارٍ الآن: إغراق السيرفر بالطلبات",
    "Malware": "اختراق تم: بيانات تُسرق وتُرسل للخارج الآن",
    "هجوم مجهول Zero-Day": "هجوم جديد غير معروف، اكتشفته طبقة كشف الشذوذ",
}
advice = {
    "طبيعي": "اتصال آمن، السماح بالمرور.",
    "DDoS": "حظر IP فوراً وتفعيل تحديد معدل الطلبات.",
    "Brute Force": "قفل الحساب وتفعيل التحقق بخطوتين وحظر المصدر.",
    "Port Scan": "حظر المصدر وإغلاق المنافذ غير المستخدمة قبل ما يلقى ثغرة.",
    "Malware": "عزل الجهاز عن الشبكة ومنع الإرسال للخارج وفحصه.",
    "هجوم مجهول Zero-Day": "حظر فوري وعزل الاتصال وتنبيه عاجل لفريق الأمن.",
}

def analyze(conn):
    probs = best.predict_proba(conn)[0]
    label = list(best.classes_)[int(np.argmax(probs))]
    conf = probs.max() * 100
    strange = anomaly.predict(scaler.transform(conn))[0] == -1
    if label == "طبيعي" and strange:
        label = "هجوم مجهول Zero-Day"
    return label, conf, probs

st.title("🛡️ درع الشبكة: اكتشاف الهكر والتنبؤ بالاختراق")
st.write("نظام حماية بطبقتين للشركات: يتنبأ بالاختراق من مرحلة الاستطلاع، ويصنف نوع الهجوم، ويكتشف الهجمات المجهولة Zero-Day، ويحظر المهاجم تلقائياً.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("اتصالات محللة", len(df))
c2.metric("هجمات مكتشفة", int((y != "طبيعي").sum()))
c3.metric("دقة أفضل نموذج", f"{results[best_name]*100:.1f}%")
c4.metric("طبقات الحماية", "2")

tab1, tab2, tab3, tab4 = st.tabs(
    ["🔴 مراقبة مباشرة", "🚨 فحص اتصال مشبوه", "📊 تحليل الشبكة", "🧠 النماذج"])

with tab1:
    if st.button("▶️ تشغيل المراقبة المباشرة"):
        live = df.sample(25, random_state=int(np.random.randint(0, 9999))).copy()
        records = []
        for _, r in live.iterrows():
            label, conf, _ = analyze(r[X.columns].to_frame().T)
            ip = (f"185.220.{np.random.randint(1,254)}.{np.random.randint(1,254)}"
                  if label != "طبيعي" else
                  f"192.168.1.{np.random.randint(2,254)}")
            records.append({
                "عنوان IP": ip, "تصنيف النظام": label,
                "الثقة %": round(conf), "درجة الخطورة": severity[label],
                "الحالة": "✅ آمن" if label == "طبيعي" else "🚨 محظور",
                "الإجراء": advice[label]})
        out = pd.DataFrame(records).sort_values("درجة الخطورة", ascending=False)
        attacks = int((out["الحالة"] == "🚨 محظور").sum())
        threat = attacks / len(out) * 100
        a, b = st.columns([1, 2])
        fig = go.Figure(go.Indicator(mode="gauge+number", value=threat,
            title={"text": "مستوى التهديد %"},
            gauge={"axis": {"range": [0, 100]},
                   "bar": {"color": "#dc3545" if threat > 40 else "#198754"}}))
        a.plotly_chart(fig, use_container_width=True)
        a.metric("مهاجمون تم حظرهم", attacks)
        b.dataframe(out, use_container_width=True)
        st.download_button("⬇️ تحميل التقرير الأمني",
                           out.to_csv(index=False).encode("utf-8-sig"),
                           "security_report.csv", "text/csv")
    else:
        st.info("اضغطي الزر، وبتدخل 25 اتصالاً مباشرة ويحللها النظام ويحظر المهاجمين.")

with tab2:
    scenario = st.selectbox("سيناريو للعرض قدام الدكتور",
        ["مستخدم طبيعي", "هكر يفحص المنافذ", "هكر يخمن كلمة المرور",
         "هجوم DDoS", "سرقة بيانات", "هجوم مجهول Zero-Day"])
    presets = {
        "مستخدم طبيعي": [30, 5000, 50, 0, 1, 5],
        "هكر يفحص المنافذ": [5, 300, 200, 0, 90, 100],
        "هكر يخمن كلمة المرور": [60, 1000, 80, 45, 1, 20],
        "هجوم DDoS": [2, 800, 500, 0, 1, 300],
        "سرقة بيانات": [120, 95000, 300, 1, 2, 15],
        "هجوم مجهول Zero-Day": [8, 45000, 420, 18, 35, 180],
    }
    v = presets[scenario]
    a, b = st.columns(2)
    dur   = a.slider("مدة الاتصال بالثواني", 0, 200, int(v[0]), key=f"dur_{scenario}")
    byt   = b.slider("حجم البيانات المرسلة", 0, 150000, int(v[1]), key=f"byt_{scenario}")
    pkt   = a.slider("عدد الحزم", 1, 800, int(v[2]), key=f"pkt_{scenario}")
    fail  = b.slider("محاولات دخول فاشلة", 0, 80, int(v[3]), key=f"fail_{scenario}")
    ports = a.slider("منافذ مختلفة جربها", 1, 150, int(v[4]), key=f"ports_{scenario}")
    rate  = b.slider("طلبات بالثانية", 0, 500, int(v[5]), key=f"rate_{scenario}")

    conn = pd.DataFrame([[dur, byt, pkt, fail, ports, rate]], columns=X.columns)
    label, conf, probs = analyze(conn)
    if label == "طبيعي":
        st.success(f"✅ اتصال طبيعي وآمن، ثقة {conf:.1f}%")
    else:
        st.error(f"🚨 {label}، ثقة {conf:.1f}%، درجة الخطورة {severity[label]} من 100، وتم حظر المهاجم.")
    st.write("**مرحلة الهجوم:**", stage[label])
    st.write("**إجراء الحماية:**", advice[label])
    chart = pd.DataFrame({"التصنيف": list(best.classes_), "النسبة %": probs * 100})
    st.plotly_chart(px.bar(chart, x="التصنيف", y="النسبة %", color="التصنيف"),
                    use_container_width=True)

with tab3:
    st.plotly_chart(px.scatter(df, x="طلبات بالثانية", y="عدد الحزم",
                    color="النوع", size="حجم البيانات"), use_container_width=True)
    st.write("كل هجوم له بصمة: DDoS طلبات وحزم هائلة، والطبيعي هادي تحت على اليسار.")
    st.plotly_chart(px.box(df, x="النوع", y="محاولات دخول فاشلة", color="النوع"),
                    use_container_width=True)
    st.write("تخمين كلمات المرور وحده محاولاته الفاشلة عالية، فهذي علامته قبل ما ينجح بالدخول.")
    st.dataframe(df.groupby("النوع").mean(numeric_only=True).round(1),
                 use_container_width=True)

with tab4:
    comp = pd.DataFrame({"النموذج": list(results.keys()),
                         "الدقة %": [v * 100 for v in results.values()]})
    st.plotly_chart(px.bar(comp, x="النموذج", y="الدقة %", text_auto=".1f"),
                    use_container_width=True)
    st.write(f"أفضل نموذج هو {best_name}، وهو المستخدم في الفحص.")
    imp = pd.DataFrame({"المؤشر": X.columns,
                        "الأهمية": forest.feature_importances_}).sort_values("الأهمية")
    st.plotly_chart(px.bar(imp, x="الأهمية", y="المؤشر", orientation="h"),
                    use_container_width=True)
    labels = sorted(y.unique())
    cm = confusion_matrix(y_test, best.predict(X_test), labels=labels)
    st.plotly_chart(px.imshow(cm, text_auto=True, x=labels, y=labels,
                    labels=dict(x="تنبؤ النموذج", y="الحقيقة")),
                    use_container_width=True)
    st.text(classification_report(y_test, best.predict(X_test)))
