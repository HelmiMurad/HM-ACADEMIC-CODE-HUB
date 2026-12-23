from pathlib import Path
import numpy as np, pandas as pd
from sklearn.datasets import make_classification
out=Path(__file__).parent/"data"/"demo_transactions.csv"
X,y=make_classification(n_samples=2400,n_features=30,n_informative=12,n_redundant=8,weights=[.965,.035],flip_y=.015,random_state=42)
cols=["Time"]+[f"V{i}" for i in range(1,29)]+["Amount"]
df=pd.DataFrame(X,columns=cols)
df["Time"]=(np.abs(df["Time"])*800).astype(int)
df["Amount"]=(np.abs(df["Amount"])*35).round(2)
df["Class"]=y
df.to_csv(out,index=False)
print("Demo data created:",out)
