# -*- coding: utf-8 -*-
"""Stroke Risk Prediction - bilingual dark desktop app."""
import os, sqlite3
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from joblib import dump, load
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "healthcare-dataset-stroke-data.csv")
MODEL = os.path.join(ROOT, "stroke_model.joblib")
DB = os.path.join(ROOT, "stroke_history.db")
FEATURES = ["gender","age","hypertension","heart_disease","ever_married","work_type","Residence_type","avg_glucose_level","bmi","smoking_status"]
CAT = ["gender","ever_married","work_type","Residence_type","smoking_status"]
NUM = [c for c in FEATURES if c not in CAT]
BG, SIDE, PANEL, FIELD = "#101820", "#0b1319", "#182631", "#223744"
FG, MUTED, TEAL, GOLD, BORDER = "#edf4f8", "#9fb2bf", "#28b8a6", "#f2b84b", "#2c4350"

def db_init():
    with sqlite3.connect(DB) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS predictions(
        id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL,
        age REAL NOT NULL, probability REAL NOT NULL, prediction INTEGER NOT NULL)""")

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.lang = "both"
        self.model = None
        self.inputs = {}
        self.title("Stroke Risk Prediction | AI Healthcare")
        self.geometry("1220x790")
        self.minsize(1000, 680)
        self.configure(bg=BG)
        db_init()
        self.styles()
        self.shell()
        self.make_dashboard()
        self.make_prediction()
        self.make_history()
        self.make_about()
        self.load_model()
        self.show("dashboard")
        self.refresh_dashboard()
        self.refresh_history()

    def tr(self, ar, en):
        return ar if self.lang == "arabic" else en if self.lang == "english" else ar + "  |  " + en

    def styles(self):
        s=ttk.Style(self); s.theme_use("clam")
        s.configure(".", background=BG, foreground=FG, font=("Segoe UI",10))
        s.configure("TFrame", background=BG)
        s.configure("TLabel", background=BG, foreground=FG)
        s.configure("TButton", background=FIELD, foreground=FG, padding=(12,9), borderwidth=0)
        s.map("TButton", background=[("active",TEAL)], foreground=[("active",BG)])
        s.configure("Accent.TButton", background=TEAL, foreground=BG, padding=(14,10), font=("Segoe UI",10,"bold"))
        s.configure("Nav.TButton", background=SIDE, foreground=MUTED, anchor="w", padding=(14,12))
        s.configure("TEntry", fieldbackground=FIELD, foreground=FG, insertcolor=FG, padding=8)
        s.configure("TCombobox", fieldbackground=FIELD, background=FIELD, foreground=FG, arrowcolor=TEAL, padding=7)
        s.map("TCombobox", fieldbackground=[("readonly",FIELD)], foreground=[("readonly",FG)])
        s.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=FG, rowheight=34)
        s.configure("Treeview.Heading", background=FIELD, foreground=FG, padding=8)

    def shell(self):
        self.sidebar=tk.Frame(self,bg=SIDE,width=225); self.sidebar.pack(side="left",fill="y"); self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar,text="✚  STROKE AI",bg=SIDE,fg=TEAL,font=("Segoe UI",17,"bold")).pack(anchor="w",padx=18,pady=(25,4))
        tk.Label(self.sidebar,text=self.tr("نظام صحي ذكي","SMART HEALTH SYSTEM"),bg=SIDE,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w",padx=18,pady=(0,28))
        self.nav={}
        for key,icon,ar,en in [("dashboard","⌂","لوحة التحكم","Dashboard"),("prediction","✚","التنبؤ","Prediction"),("history","▤","سجل النتائج","History"),("about","ⓘ","عن المشروع","About")]:
            b=ttk.Button(self.sidebar,text=f"{icon}  {self.tr(ar,en)}",style="Nav.TButton",command=lambda k=key:self.show(k))
            b.pack(fill="x",padx=8,pady=3); self.nav[key]=(b,icon,ar,en)
        tk.Frame(self.sidebar,bg=BORDER,height=1).pack(fill="x",padx=15,pady=18)
        self.status=tk.Label(self.sidebar,text="",bg=SIDE,fg=TEAL,justify="left",wraplength=185,font=("Segoe UI",9))
        self.status.pack(anchor="w",padx=18)
        ttk.Button(self.sidebar,text="🌐  اللغة / Language",command=self.toggle_language).pack(side="bottom",fill="x",padx=12,pady=16)
        self.main=tk.Frame(self,bg=BG); self.main.pack(side="right",fill="both",expand=True)
        head=tk.Frame(self.main,bg=BG); head.pack(fill="x",padx=28,pady=(22,10))
        self.title_label=tk.Label(head,text="",bg=BG,fg=FG,font=("Segoe UI",21,"bold")); self.title_label.pack(side="left")
        tk.Label(head,text="AI  •  MACHINE LEARNING  •  HEALTHCARE",bg=BG,fg=TEAL,font=("Segoe UI",9,"bold")).pack(side="right",pady=8)
        self.body=tk.Frame(self.main,bg=BG); self.body.pack(fill="both",expand=True,padx=28,pady=(8,22))
        self.pages={}

    def page(self,key):
        f=tk.Frame(self.body,bg=BG); self.pages[key]=f; return f

    def show(self,key):
        for f in self.pages.values(): f.pack_forget()
        self.pages[key].pack(fill="both",expand=True)
        names={"dashboard":self.tr("لوحة التحكم","Dashboard"),"prediction":self.tr("بيانات المريض والتنبؤ","Patient prediction"),"history":self.tr("سجل التنبؤات","Prediction history"),"about":self.tr("عن المشروع","About")}
        self.title_label.config(text=names[key])
        for k,(b,ic,ar,en) in self.nav.items():
            b.configure(text=f"{ic}  {self.tr(ar,en)}",style="Accent.TButton" if k==key else "Nav.TButton")
        if key=="dashboard": self.refresh_dashboard()
        if key=="history": self.refresh_history()

    def toggle_language(self):
        self.lang={"both":"arabic","arabic":"english","english":"both"}[self.lang]
        self.rebuild_labels()

    def rebuild_labels(self):
        # Recreate the application to refresh bilingual static labels while retaining the database/model.
        current=next((k for k,f in self.pages.items() if f.winfo_manager()=="pack"),"dashboard")
        for f in self.pages.values(): f.destroy()
        self.pages={}
        self.make_dashboard(); self.make_prediction(); self.make_history(); self.make_about()
        self.show(current); self.refresh_dashboard(); self.refresh_history(); self.update_status()

    def card(self,parent,ar,en,col,color=FG):
        f=tk.Frame(parent,bg=PANEL,highlightbackground=BORDER,highlightthickness=1)
        f.grid(row=0,column=col,sticky="nsew",padx=6)
        tk.Label(f,text=self.tr(ar,en),bg=PANEL,fg=MUTED).pack(anchor="w",padx=16,pady=(15,4))
        v=tk.Label(f,text="0",bg=PANEL,fg=color,font=("Segoe UI",25,"bold")); v.pack(anchor="w",padx=16,pady=(0,15))
        return v

    def make_dashboard(self):
        p=self.page("dashboard")
        tk.Label(p,text=self.tr("مرحباً بك في نظام التنبؤ بمخاطر السكتة الدماغية","Welcome to Stroke Risk Prediction"),bg=BG,fg=FG,font=("Segoe UI",15,"bold")).pack(anchor="w",pady=(5,4))
        tk.Label(p,text=self.tr("ملخص سريع للنظام وآخر النتائج المحفوظة.","Overview of the system and saved prediction activity."),bg=BG,fg=MUTED).pack(anchor="w",pady=(0,18))
        row=tk.Frame(p,bg=BG); row.pack(fill="x")
        for i in range(3): row.grid_columnconfigure(i,weight=1)
        self.total=self.card(row,"إجمالي التنبؤات","Total predictions",0)
        self.high=self.card(row,"إشارات أعلى","Higher signals",1,GOLD)
        self.low=self.card(row,"إشارات أقل","Lower signals",2,TEAL)
        lower=tk.Frame(p,bg=BG); lower.pack(fill="both",expand=True,pady=18)
        left=tk.Frame(lower,bg=PANEL,highlightbackground=BORDER,highlightthickness=1); left.pack(side="left",fill="both",expand=True,padx=(0,7))
        tk.Label(left,text=self.tr("حالة النظام","System status"),bg=PANEL,fg=FG,font=("Segoe UI",13,"bold")).pack(anchor="w",padx=18,pady=(18,8))
        self.dash_status=tk.Label(left,text="",bg=PANEL,fg=MUTED,wraplength=400,justify="left"); self.dash_status.pack(anchor="w",padx=18)
        ttk.Button(left,text=self.tr("بدء تنبؤ جديد","Start a prediction"),style="Accent.TButton",command=lambda:self.show("prediction")).pack(anchor="w",padx=18,pady=20)
        right=tk.Frame(lower,bg=PANEL,highlightbackground=BORDER,highlightthickness=1); right.pack(side="right",fill="both",expand=True,padx=(7,0))
        tk.Label(right,text=self.tr("توزيع نتائج التنبؤ","Prediction distribution"),bg=PANEL,fg=FG,font=("Segoe UI",13,"bold")).pack(anchor="w",padx=15,pady=12)
        self.chart=tk.Frame(right,bg=PANEL); self.chart.pack(fill="both",expand=True,padx=8,pady=5)

    def refresh_dashboard(self):
        if not hasattr(self,"total"): return
        with sqlite3.connect(DB) as c: total,hi,lo=c.execute("SELECT COUNT(*),COALESCE(SUM(prediction=1),0),COALESCE(SUM(prediction=0),0) FROM predictions").fetchone()
        self.total.config(text=str(total)); self.high.config(text=str(hi)); self.low.config(text=str(lo))
        self.dash_status.config(text=self.tr("النموذج جاهز للاستخدام." if self.model else "لا يوجد نموذج مدرّب. أضف ملف البيانات ثم درّب النموذج من صفحة التنبؤ.","A trained model is ready." if self.model else "No trained model. Add the dataset and train from the Prediction page."))
        for w in self.chart.winfo_children(): w.destroy()
        fig=Figure(figsize=(4,2.4),dpi=100,facecolor=PANEL); ax=fig.add_subplot(111); ax.set_facecolor(PANEL)
        if total:
            ax.pie([hi,lo],labels=[self.tr("إشارة أعلى","Higher"),self.tr("إشارة أقل","Lower")],autopct="%1.0f%%",colors=[GOLD,TEAL],textprops={"color":FG,"fontsize":9},wedgeprops={"width":.4,"edgecolor":PANEL})
        else:
            ax.text(.5,.5,self.tr("لا توجد نتائج بعد","No predictions yet"),color=MUTED,ha="center",va="center"); ax.set_axis_off()
        fig.tight_layout(); canvas=FigureCanvasTkAgg(fig,master=self.chart); canvas.draw(); canvas.get_tk_widget().pack(fill="both",expand=True)

    def make_prediction(self):
        p=self.page("prediction")
        tk.Label(p,text=self.tr("أدخل البيانات الصحية لتشغيل نموذج تعلّم الآلة.","Enter health information to run the machine-learning model."),bg=BG,fg=MUTED).pack(anchor="w",pady=(0,12))
        self.form=tk.Frame(p,bg=PANEL,highlightbackground=BORDER,highlightthickness=1); self.form.pack(fill="both",expand=True)
        self.fields=[("age","العمر","Age","entry","45"),("gender","الجنس","Gender","combo",["Female","Male","Other"]),("hypertension","ارتفاع ضغط الدم","Hypertension","combo",["لا","نعم"]),("heart_disease","أمراض القلب","Heart disease","combo",["لا","نعم"]),("avg_glucose_level","متوسط الجلوكوز","Average glucose","entry","100"),("bmi","مؤشر كتلة الجسم","BMI","entry","25"),("ever_married","الحالة الاجتماعية","Ever married","combo",["No","Yes"]),("work_type","نوع العمل","Work type","combo",["Private","Self-employed","Govt_job","children","Never_worked"]),("Residence_type","نوع السكن","Residence type","combo",["Urban","Rural"]),("smoking_status","حالة التدخين","Smoking status","combo",["never smoked","formerly smoked","smokes","Unknown"])]
        self.render_fields()
        actions=tk.Frame(self.form,bg=PANEL); actions.pack(fill="x",padx=22,pady=10)
        ttk.Button(actions,text=self.tr("تنفيذ التنبؤ","Run prediction"),style="Accent.TButton",command=self.predict).pack(side="left",padx=(0,8))
        ttk.Button(actions,text=self.tr("تدريب النموذج","Train model"),command=self.train).pack(side="left")
        self.result=tk.Label(self.form,text=self.tr("ستظهر نتيجة التحليل هنا.","Prediction result will appear here."),bg=FIELD,fg=FG,justify="left",anchor="w",padx=15,pady=14,wraplength=750)
        self.result.pack(fill="x",padx=22,pady=(2,18))

    def render_fields(self):
        for w in self.form.winfo_children(): w.destroy()
        grid=tk.Frame(self.form,bg=PANEL); grid.pack(fill="x",padx=20,pady=14)
        grid.grid_columnconfigure(0,weight=1); grid.grid_columnconfigure(1,weight=1)
        self.inputs={}
        for i,(key,ar,en,kind,val) in enumerate(self.fields):
            r,c=divmod(i,2); cell=tk.Frame(grid,bg=PANEL); cell.grid(row=r,column=c,sticky="ew",padx=10,pady=7)
            tk.Label(cell,text=self.tr(ar,en),bg=PANEL,fg=MUTED,font=("Segoe UI",9,"bold")).pack(anchor="w",pady=(0,4))
            w=ttk.Entry(cell) if kind=="entry" else ttk.Combobox(cell,state="readonly",values=val)
            if kind=="entry": w.insert(0,val)
            else: w.current(0)
            w.pack(fill="x"); self.inputs[key]=w

    def read_patient(self):
        d={}
        for k,w in self.inputs.items():
            v=w.get().strip()
            if k in ("age","avg_glucose_level","bmi"):
                try: d[k]=float(v)
                except ValueError: raise ValueError(f"Invalid numeric value: {k}")
            elif k in ("hypertension","heart_disease"): d[k]=1 if v=="نعم" else 0
            else: d[k]=v
        if not 0<=d["age"]<=100: raise ValueError(self.tr("العمر يجب أن يكون بين 0 و100.","Age must be between 0 and 100."))
        if not 40<=d["avg_glucose_level"]<=500: raise ValueError(self.tr("متوسط الجلوكوز يجب أن يكون بين 40 و500.","Average glucose must be between 40 and 500."))
        if not 10<=d["bmi"]<=80: raise ValueError(self.tr("مؤشر كتلة الجسم يجب أن يكون بين 10 و80.","BMI must be between 10 and 80."))
        return d

    def train(self):
        if not os.path.isfile(DATA):
            messagebox.showerror(self.tr("البيانات غير موجودة","Dataset missing"),self.tr("ضع healthcare-dataset-stroke-data.csv داخل مجلد data.","Place healthcare-dataset-stroke-data.csv inside the data folder.")); return
        try:
            df=pd.read_csv(DATA); required=FEATURES+["stroke"]
            missing=[x for x in required if x not in df.columns]
            if missing: raise ValueError("Missing columns: "+", ".join(missing))
            df=df[required].copy()
            for col in ["age","avg_glucose_level","bmi","hypertension","heart_disease","stroke"]: df[col]=pd.to_numeric(df[col],errors="coerce")
            df=df.dropna(subset=["stroke"]); df["stroke"]=df["stroke"].astype(int)
            if not set(df.stroke.unique()).issubset({0,1}) or df.stroke.nunique()!=2 or df.stroke.value_counts().min()<2: raise ValueError("Dataset must contain enough examples for both stroke classes (0 and 1).")
            X,y=df[FEATURES],df.stroke
            numeric=Pipeline([("imputer",SimpleImputer(strategy="median")),("scaler",StandardScaler())])
            categorical=Pipeline([("imputer",SimpleImputer(strategy="most_frequent")),("encoder",OneHotEncoder(handle_unknown="ignore"))])
            prep=ColumnTransformer([("numeric",numeric,NUM),("categorical",categorical,CAT)])
            candidate=Pipeline([("preprocess",prep),("classifier",RandomForestClassifier(n_estimators=150,class_weight="balanced_subsample",min_samples_leaf=2,random_state=42,n_jobs=-1))])
            Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.20,random_state=42,stratify=y)
            candidate.fit(Xtr,ytr); pred=candidate.predict(Xte); probs=candidate.predict_proba(Xte)[:,1]
            auc=roc_auc_score(yte,probs); dump(candidate,MODEL); self.model=candidate; self.update_status()
            report=(f"Training completed on {len(df):,} records\\nAccuracy: {accuracy_score(yte,pred):.3f} | Precision: {precision_score(yte,pred,zero_division=0):.3f}\\nRecall: {recall_score(yte,pred,zero_division=0):.3f} | F1: {f1_score(yte,pred,zero_division=0):.3f} | ROC-AUC: {auc:.3f}\\nConfusion matrix:\\n{confusion_matrix(yte,pred,labels=[0,1])}\\n\\nEducational use only — not a medical diagnosis.")
            self.result.config(text=report,fg=TEAL); self.refresh_dashboard()
            messagebox.showinfo(self.tr("نجاح","Success"),self.tr("تم تدريب النموذج وحفظه.","Model trained and saved."))
        except Exception as e: messagebox.showerror(self.tr("خطأ التدريب","Training error"),str(e))

    def predict(self):
        if self.model is None:
            messagebox.showwarning(self.tr("النموذج غير جاهز","Model not ready"),self.tr("أضف البيانات ودرّب النموذج أولاً.","Add the dataset and train the model first.")); return
        try:
            patient=self.read_patient(); prob=float(self.model.predict_proba(pd.DataFrame([patient]))[0,1]); pred=int(prob>=.5)
            ar="إشارة احتمالية أعلى داخل النموذج" if pred else "إشارة احتمالية أقل داخل النموذج"
            en="Higher model signal" if pred else "Lower model signal"
            self.result.config(text=f"{self.tr(ar,en)}\\n\\n{self.tr('قيمة النموذج','Model probability')}: {prob*100:.1f}%\\n\\n{self.tr('هذه ليست نسبة خطر طبي شخصي ولا تشخيصاً.','This is not a personal medical risk estimate or diagnosis.')}",fg=GOLD if pred else TEAL)
            with sqlite3.connect(DB) as con: con.execute("INSERT INTO predictions(created_at,age,probability,prediction) VALUES(?,?,?,?)",(datetime.now().strftime("%Y-%m-%d %H:%M:%S"),patient["age"],prob,pred))
            self.refresh_history(); self.refresh_dashboard()
        except Exception as e: messagebox.showerror(self.tr("فشل التنبؤ","Prediction failed"),str(e))

    def make_history(self):
        p=self.page("history")
        bar=tk.Frame(p,bg=BG); bar.pack(fill="x",pady=(0,12))
        tk.Label(bar,text=self.tr("آخر 100 نتيجة محفوظة محلياً.","Latest 100 locally saved predictions."),bg=BG,fg=MUTED).pack(side="left")
        ttk.Button(bar,text=self.tr("تحديث","Refresh"),command=self.refresh_history).pack(side="right")
        wrap=tk.Frame(p,bg=PANEL,highlightbackground=BORDER,highlightthickness=1); wrap.pack(fill="both",expand=True)
        cols=("date","age","prob","result"); self.table=ttk.Treeview(wrap,columns=cols,show="headings")
        for c,ar,en,width in [("date","التاريخ والوقت","Date/time",240),("age","العمر","Age",100),("prob","قيمة النموذج","Model probability",170),("result","النتيجة","Output",210)]:
            self.table.heading(c,text=self.tr(ar,en)); self.table.column(c,width=width,anchor="center")
        self.table.pack(fill="both",expand=True,padx=12,pady=12)

    def refresh_history(self):
        if not hasattr(self,"table"): return
        self.table.delete(*self.table.get_children())
        with sqlite3.connect(DB) as con: rows=con.execute("SELECT created_at,age,probability,prediction FROM predictions ORDER BY id DESC LIMIT 100").fetchall()
        for date,age,prob,pred in rows:
            label=self.tr("إشارة أعلى","Higher signal") if pred else self.tr("إشارة أقل","Lower signal")
            self.table.insert("","end",values=(date,f"{age:g}",f"{prob*100:.1f}%",label))

    def make_about(self):
        p=self.page("about")
        box=tk.Frame(p,bg=PANEL,highlightbackground=BORDER,highlightthickness=1); box.pack(fill="both",expand=True)
        tk.Label(box,text="STROKE RISK PREDICTION",bg=PANEL,fg=TEAL,font=("Segoe UI",20,"bold")).pack(anchor="w",padx=24,pady=(25,12))
        info=("مشروع تعليمي يستخدم Python وتعلّم الآلة لتحليل بيانات صحية وتجربة التصنيف باستخدام Random Forest.\\n\\n"
              "Educational project using Python and machine learning to analyze health data with Random Forest.\\n\\n"
              "Libraries: Pandas, Scikit-learn, Joblib, Matplotlib, Tkinter, SQLite.\\n\\n"
              "إعداد الطلاب: عبدالباسط الوصابي، بشار اليعري، أكرم زياد\\nالمشرف: الدكتور حلمي مراد\\nالقسم: تقنية المعلومات IT - المستوى الثاني\\n\\n"
              "تنبيه: النظام تعليمي وبحثي فقط، وليس أداة تشخيص أو بديلاً عن الطبيب.\\n"
              "Medical notice: Educational/research use only. Not a diagnostic tool or substitute for a clinician.")
        tk.Label(box,text=info,bg=PANEL,fg=FG,justify="left",anchor="nw",wraplength=850,font=("Segoe UI",11)).pack(fill="both",padx=24,pady=8)

    def load_model(self):
        if os.path.isfile(MODEL):
            try: self.model=load(MODEL)
            except Exception: self.model=None
        self.update_status()

    def update_status(self):
        self.status.config(text=self.tr("حالة النموذج: جاهز" if self.model else "حالة النموذج: غير مدرّب","Model status: Ready" if self.model else "Model status: Not trained"),fg=TEAL if self.model else GOLD)

if __name__=="__main__":
    App().mainloop()
