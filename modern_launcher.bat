@echo off
echo ====================================
echo   UnifiedJarvis Modern Launcher
echo ====================================
echo.
echo Starting modern launcher...
echo.

cd /d "%~dp0"

REM Activate virtual environment
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

REM Start the web UI in background
start /B python -m unifiedjarvis.cli web

REM Wait a moment for server to start
timeout /t 3 /nobreak

REM Open browser
start http://127.0.0.1:8000

echo.
echo ====================================
echo   UnifiedJarvis Web UI
echo ====================================
echo.
echo Web UI should be opening in your browser...
echo Press Ctrl+C to stop the server
echo.

REM Keep window open
pause
