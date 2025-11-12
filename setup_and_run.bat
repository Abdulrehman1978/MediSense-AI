@echo off
echo ============================================
echo Disease Symptom Checker - FREE Setup
echo ============================================
echo.
echo This system runs 100%% FREE with local models!
echo No API keys or payment required.
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install requirements
echo Installing dependencies (this may take a few minutes)...
pip install -r requirements.txt
echo.

REM Check for Ollama
echo Checking for Ollama (recommended FREE LLM)...
curl -s -o nul http://localhost:11434/api/tags 2>nul
if %errorlevel% equ 0 (
    echo [OK] Ollama is running! Using local models.
    echo.
) else (
    echo [!] Ollama not detected.
    echo.
    echo OPTION 1: Install Ollama (RECOMMENDED)
    echo   1. Download from: https://ollama.ai
    echo   2. Install and run: ollama run llama3.2
    echo   3. Run this script again
    echo.
    echo OPTION 2: Use Hugging Face models (works without Ollama)
    echo   Will download model automatically on first run (~1GB)
    echo.
    echo Continuing with Hugging Face models...
    echo.
)

REM Run the application
echo.
echo ============================================
echo Starting Disease Symptom Checker...
echo ============================================
echo.
python main.py --demo

echo.
echo ============================================
echo.
echo To run again, use one of these commands:
echo   python main.py --demo                    (demo mode)
echo   python main.py --interactive              (interactive)
echo   python main.py --symptoms "fever,cough"   (single query)
echo.
pause
