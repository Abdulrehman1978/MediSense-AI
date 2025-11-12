@echo off
echo ============================================
echo Disease Symptom Checker - Web Interface
echo ============================================
echo.
echo Starting web interface in your browser...
echo.
echo The app will open automatically at:
echo http://localhost:8501
echo.
echo To stop the server, press Ctrl+C in this window
echo.
echo ============================================
echo.

REM Disable TensorFlow (not needed, we use PyTorch only)
set TRANSFORMERS_NO_TF=1
set TF_ENABLE_ONEDNN_OPTS=0

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

REM Start Streamlit
streamlit run app.py

pause
