@echo off
cd /d "%~dp0"
if not exist .venv python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist data\demo_transactions.csv python make_demo_data.py
if not exist models\fraud_model.joblib python train_model.py
streamlit run app.py
pause
