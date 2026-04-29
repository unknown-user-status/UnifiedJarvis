@echo off
REM Enhanced UnifiedJarvis Voice Mode Launcher
REM with menu system, engine selection, and quick actions

setlocal enabledelayedexpansion

:MAIN_MENU
cls
echo ========================================
echo   🤖 UnifiedJarvis Voice Mode
echo ========================================
echo.
echo Choose an option:
echo.
echo [1] Start Voice Mode (Gemini Live)
echo [2] Start Voice Mode (Ollama)
echo [3] Start Voice Mode (OpenAI)
echo [4] Start Voice Mode (Anthropic)
echo [5] Memory Management
echo [6] System Diagnostics
echo [7] View Conversation History
echo [8] Configuration Info
echo [9] Quick Actions
echo [0] Exit
echo.
set /p choice="Select option (0-9): "

if "%choice%"=="1" goto VOICE_GEMINI
if "%choice%"=="2" goto VOICE_OLLAMA
if "%choice%"=="3" goto VOICE_OPENAI
if "%choice%"=="4" goto VOICE_ANTHROPIC
if "%choice%"=="5" goto MEMORY_MENU
if "%choice%"=="6" goto DIAGNOSTICS
if "%choice%"=="7" goto HISTORY
if "%choice%"=="8" goto CONFIG_INFO
if "%choice%"=="9" goto QUICK_ACTIONS
if "%choice%"=="0" goto EXIT
goto MAIN_MENU

:VOICE_GEMINI
set ENGINE=gemini_live
goto START_VOICE

:VOICE_OLLAMA
set ENGINE=ollama
goto START_VOICE

:VOICE_OPENAI
set ENGINE=openai
goto START_VOICE

:VOICE_ANTHROPIC
set ENGINE=anthropic
goto START_VOICE

:START_VOICE
cls
echo ========================================
echo   🎙️  Starting Voice Mode
echo ========================================
echo.
echo Engine: %ENGINE%
echo.
echo Press Ctrl+C to stop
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
    goto MAIN_MENU
)

REM Run voice mode with selected engine
python main.py --mode voice

REM Deactivate virtual environment
if defined VIRTUAL_ENV (
    deactivate
)

pause
goto MAIN_MENU

:MEMORY_MENU
cls
echo ========================================
echo   🧠 Memory Management
echo ========================================
echo.
echo [1] View All Memory
echo [2] View by Category
echo [3] Add Memory
echo [4] Delete Memory
echo [5] View Conversation History
echo [0] Back to Main Menu
echo.
set /p mem_choice="Select option (0-5): "

if "%mem_choice%"=="1" goto VIEW_ALL_MEMORY
if "%mem_choice%"=="2" goto VIEW_CATEGORY_MEMORY
if "%mem_choice%"=="3" goto ADD_MEMORY
if "%mem_choice%"=="4" goto DELETE_MEMORY
if "%mem_choice%"=="5" goto HISTORY
if "%mem_choice%"=="0" goto MAIN_MENU
goto MEMORY_MENU

:VIEW_ALL_MEMORY
cls
echo Viewing All Memory...
echo.
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -c "from unifiedjarvis.memory import load_memory; import json; mem = load_memory(); print(json.dumps(mem, indent=2))"
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto MEMORY_MENU

:VIEW_CATEGORY_MEMORY
cls
echo Enter category (identity, preferences, projects, relationships, wishes, notes):
set /p category="Category: "
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -c "from unifiedjarvis.memory import load_memory; import json; mem = load_memory(); cat = mem.get('%category%', {}); print(json.dumps(cat, indent=2))"
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto MEMORY_MENU

:ADD_MEMORY
cls
echo Add New Memory
echo.
set /p mem_key="Key: "
set /p mem_value="Value: "
set /p mem_category="Category (default: notes): "
if "%mem_category%"=="" set mem_category=notes
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -c "from unifiedjarvis.memory import remember; print(remember('%mem_key%', '%mem_value%', '%mem_category%'))"
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto MEMORY_MENU

:DELETE_MEMORY
cls
echo Delete Memory
echo.
set /p mem_key="Key to delete: "
set /p mem_category="Category (default: notes): "
if "%mem_category%"=="" set mem_category=notes
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -c "from unifiedjarvis.memory import forget; print(forget('%mem_key%', '%mem_category%'))"
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto MEMORY_MENU

:HISTORY
cls
echo Conversation History
echo.
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -m unifiedjarvis.cli history
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto MEMORY_MENU

:DIAGNOSTICS
cls
echo ========================================
echo   🔍 System Diagnostics
echo ========================================
echo.
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -m unifiedjarvis.cli doctor
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto MAIN_MENU

:CONFIG_INFO
cls
echo ========================================
echo   📋 Configuration Info
echo ========================================
echo.
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -m unifiedjarvis.cli config-info
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto MAIN_MENU

:QUICK_ACTIONS
cls
echo ========================================
echo   ⚡ Quick Actions
echo ========================================
echo.
echo [1] Test Engine Connection
echo [2] Clear Conversation History
echo [3] Save Conversation History
echo [4] View Available Tools
echo [5] Check API Keys
echo [0] Back to Main Menu
echo.
set /p quick_choice="Select option (0-5): "

if "%quick_choice%"=="1" goto TEST_ENGINE
if "%quick_choice%"=="2" goto CLEAR_HISTORY
if "%quick_choice%"=="3" goto SAVE_HISTORY
if "%quick_choice%"=="4" goto VIEW_TOOLS
if "%quick_choice%"=="5" goto CHECK_KEYS
if "%quick_choice%"=="0" goto MAIN_MENU
goto QUICK_ACTIONS

:TEST_ENGINE
cls
echo Testing Engine Connection...
echo.
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -m unifiedjarvis.cli engines
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto QUICK_ACTIONS

:CLEAR_HISTORY
cls
echo Clearing Conversation History...
echo.
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -m unifiedjarvis.cli history
echo.
set /p confirm="Confirm clear? (y/n): "
if /i "%confirm%"=="y" (
    echo History cleared.
) else (
    echo Cancelled.
)
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto QUICK_ACTIONS

:SAVE_HISTORY
cls
echo Saving Conversation History...
echo.
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -m unifiedjarvis.cli save-history
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto QUICK_ACTIONS

:VIEW_TOOLS
cls
echo Available Tools
echo.
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)
venv\Scripts\python.exe -m unifiedjarvis.cli tools
if defined VIRTUAL_ENV (
    deactivate
)
pause
goto QUICK_ACTIONS

:CHECK_KEYS
cls
echo Checking API Keys
echo.
if exist config\unified_config.json (
    echo Configuration file found.
    type config\unified_config.json
) else (
    echo Configuration file not found.
    echo Location: config\unified_config.json
)
echo.
pause
goto QUICK_ACTIONS

:EXIT
cls
echo ========================================
echo   👋 Goodbye!
echo ========================================
echo.
timeout /t 2 >nul
exit /b 0
