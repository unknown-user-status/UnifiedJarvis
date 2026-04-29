@echo off
REM UnifiedJarvis Web UI Launcher
REM Starts the web interface

echo Starting UnifiedJarvis Web UI...
echo.

REM Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
)

REM Install web dependencies if not already installed
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo Installing web dependencies...
    pip install fastapi uvicorn python-multipart
)

REM Start the web server
unifiedjarvis web

REM Deactivate virtual environment
if defined VIRTUAL_ENV (
    deactivate
)

pause
