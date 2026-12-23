from pathlib import Path
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, average_precision_score, roc_auc_score

BASE = Path(__file__).parent
DATA = BASE / "data" / "creditcard.csv"
if not DATA.exists():
    DATA = BASE / "data" / "demo_transactions.csv"
df = pd.read_csv(DATA).dropna()
if "Class" not in df or df["Class"].nunique() < 2:
    raise ValueError("البيانات يجب أن تحتوي Class بقيمتين 0 و1.")
X, y = df.drop(columns="Class"), df["Class"].astype(int)
X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
model = RandomForestClassifier(n_estimators=140,max_depth=14,min_samples_leaf=2,class_weight="balanced_subsample",random_state=42,n_jobs=-1)
print("Training...")
model.fit(X_train,y_train)
pred, prob = model.predict(X_test), model.predict_proba(X_test)[:,1]
out = BASE / "models" / "fraud_model.joblib"
out.parent.mkdir(exist_ok=True)
joblib.dump(model,out)
print(classification_report(y_test,pred,target_names=["Normal","Fraud"],zero_division=0))
print("Confusion matrix:\\n",confusion_matrix(y_test,pred))
print("Average precision:",average_precision_score(y_test,prob))
if y_test.nunique()==2: print("ROC-AUC:",roc_auc_score(y_test,prob))
print("Saved:",out,"rows:",len(df),"source:",DATA.name)
