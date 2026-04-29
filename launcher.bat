@echo off
REM UnifiedJarvis Launcher
REM Starts the unified menu-based interface

echo Starting UnifiedJarvis Launcher...
echo.

REM Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
)

REM Run the launcher
python unifiedjarvis_launcher.py

REM Deactivate virtual environment
if defined VIRTUAL_ENV (
    deactivate
)

pause
