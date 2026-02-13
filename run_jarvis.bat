@echo off
title J.A.R.V.I.S AI Assistant
color 0B
cls

echo.
echo   ==============================================
echo     J.A.R.V.I.S NEURAL CORE - STARTING UP
echo   ==============================================
echo.

:: ===== YOUR API KEY =====
set OPENROUTER_API_KEY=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
set PYTHONIOENCODING=utf-8
set PYTHONUNBUFFERED=1

:: ===== ACTIVATE VENV =====
echo   [1/5] Activating environment...
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo         OK
) else (
    echo         FAILED - venv not found!
    echo         Run: python -m venv venv
    pause
    exit /b 1
)

:: ===== CHECK PYTHON =====
echo   [2/5] Checking Python...
python --version
echo         OK

:: ===== START BACKEND =====
echo   [3/5] Starting backend server...
cd backend
start "JARVIS-Backend" /MIN cmd /k "python main.py"
cd ..
echo         Backend starting...

:: ===== WAIT FOR BACKEND =====
echo   [4/5] Waiting for server to be ready...
set ATTEMPTS=0

:WAIT_LOOP
set /a ATTEMPTS+=1
if %ATTEMPTS% gtr 20 (
    echo         Timeout! Backend may have issues.
    echo         Check the backend window for errors.
    goto START_UI
)

:: Check if backend is responding
curl -s http://127.0.0.1:8765/api/health >nul 2>&1
if %errorlevel% equ 0 (
    echo         Server is READY!
    goto START_UI
)

echo         Waiting... (%ATTEMPTS%/20)
timeout /t 1 /nobreak >nul
goto WAIT_LOOP

:START_UI
echo.

:: ===== ASK HOW TO OPEN =====
echo   [5/5] How do you want to open JARVIS?
echo.
echo         1. Browser (recommended - most reliable)
echo         2. Electron (desktop app)
echo.
set /p CHOICE="         Enter 1 or 2: "

if "%CHOICE%"=="1" (
    echo.
    echo         Opening in browser...
    start http://127.0.0.1:8765
) else (
    echo.
    echo         Opening Electron app...
    cd frontend
    start "JARVIS-UI" cmd /c "npx electron ."
    cd ..
)

echo.
echo   ==============================================
echo.
echo     J.A.R.V.I.S IS NOW ONLINE
echo.
echo     Browser URL: http://127.0.0.1:8765
echo.
echo     Shortcuts:
echo       Alt + J  = Show/Hide
echo       Alt + V  = Voice Mode
echo.
echo   ==============================================
echo.
echo   Press any key to SHUTDOWN JARVIS...
pause >nul

:: ===== SHUTDOWN =====
echo.
echo   Shutting down...
taskkill /FI "WINDOWTITLE eq JARVIS-Backend*" /F >nul 2>&1
taskkill /IM "electron.exe" /F >nul 2>&1
echo   JARVIS offline. Goodbye, sir.
timeout /t 2 >nul