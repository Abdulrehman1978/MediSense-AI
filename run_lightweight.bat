@echo off
echo ============================================
echo Disease Symptom Checker - LIGHTWEIGHT MODE
echo ============================================
echo.
echo Using smallest models for fastest performance!
echo - Embedding Model: paraphrase-MiniLM-L3-v2 (60MB)
echo - LLM Model: flan-t5-small (300MB)
echo.

REM Disable TensorFlow completely
set TRANSFORMERS_NO_TF=1
set TF_ENABLE_ONEDNN_OPTS=0
set TF_CPP_MIN_LOG_LEVEL=3

echo Starting web interface...
echo Browser will open at: http://localhost:8501
echo.

REM Use Python wrapper to ensure env vars are set first
py -3.10 run_app.py

pause
