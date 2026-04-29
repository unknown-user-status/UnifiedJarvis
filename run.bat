@echo off
REM UnifiedJarvis Standalone Application Launcher
REM Similar to Jarvis-MK37's main.py

echo ========================================
echo   UnifiedJarvis Standalone Application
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

echo Starting UnifiedJarvis...
echo.

REM Run the main application
python main.py %*

REM Deactivate virtual environment
if defined VIRTUAL_ENV (
    deactivate
)

pause
