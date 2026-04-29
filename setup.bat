@echo off
echo ========================================
echo   UnifiedJarvis Setup Script
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.11 or 3.12.
    pause
    exit /b 1
)

echo ✓ Python found

REM Create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing dependencies...
pip install -e .

REM Initialize configuration
echo Initializing configuration...
unifiedjarvis init

REM Run system check
echo.
echo Running system check...
unifiedjarvis doctor

echo.
echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo To get started:
echo   1. Activate the virtual environment:
echo      venv\Scripts\activate.bat
echo.
echo   2. Run voice mode:
echo      unifiedjarvis voice
echo.
echo   3. Or ask a question:
echo      unifiedjarvis ask "What is the capital of France?"
echo.
pause
