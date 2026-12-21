@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================
echo       Expert AI System Pro
echo ==========================================
where python >nul 2>nul
if errorlevel 1 (
  echo Python is not installed or not added to PATH.
  echo Install Python 3.10 or newer, then run this file again.
  pause
  exit /b 1
)
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Failed to install requirements.
  pause
  exit /b 1
)
python -m streamlit run app.py
pause
