@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  py -3.12 -m venv .venv
  if errorlevel 1 (
    echo Could not create Python 3.12 environment. Install Python 3.12 and try again.
    pause
    exit /b 1
  )
)
call .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed. Check your internet connection and Python version.
  pause
  exit /b 1
)
echo.
echo Setup complete. Choose an action:
echo 1. Train disease model
echo 2. Launch Streamlit app (requires model.joblib)
echo 3. Run sample demo (requires model.joblib)
set /p choice=Enter 1, 2, or 3:
if "%choice%"=="1" python train.py
if "%choice%"=="2" python -m streamlit run app.py
if "%choice%"=="3" python demo.py
pause
