@echo off
echo ====================================
echo   UnifiedJarvis Simple Voice Mode
echo ====================================
echo.
echo Starting voice mode with sound output...
echo.

cd /d "%~dp0"

REM Activate virtual environment
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

REM Start simple voice mode
python simple_voice.py --engine gemini_live

pause
