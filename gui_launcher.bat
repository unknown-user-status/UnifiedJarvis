@echo off
REM UnifiedJarvis GUI Launcher
REM Visual desktop application launcher

echo ========================================
echo   🤖 UnifiedJarvis GUI Launcher
echo ========================================
echo.

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
) else (
    echo ERROR: Virtual environment not found
    echo Please run setup.bat first
    pause
    exit /b 1
)

echo Starting GUI Launcher...
echo.

REM Run GUI launcher
python gui_launcher.py

REM Deactivate virtual environment
if defined VIRTUAL_ENV (
    deactivate
)

pause
