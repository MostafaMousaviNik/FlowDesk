@echo off
chcp 65001 > nul
title Pulse v2 — Personal Control Center

echo ========================================================
echo        ⚡ Pulse v2 - Personal Control Center ⚡
echo             Automatic Setup & Runner (Windows)
echo ========================================================
echo.

:: Check for Python
where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    where py >nul 2>&1
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Python is not found! Please install Python 3.10+ from python.org
        pause
        exit /b 1
    ) else (
        set PY_CMD=py
    )
) else (
    set PY_CMD=python
)

:: Create Virtual Environment if missing
if not exist ".venv" (
    echo [INFO] Creating Python virtual environment in .venv...
    %PY_CMD% -m venv .venv
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

:: Set python executable from venv
set VENV_PY=.venv\Scripts\python.exe
set VENV_PIP=.venv\Scripts\pip.exe

:: Install / Update dependencies
echo [INFO] Checking and installing Python dependencies...
"%VENV_PIP%" install --upgrade pip >nul 2>&1
"%VENV_PIP%" install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

:: Apply database migrations
echo [INFO] Applying database migrations...
"%VENV_PY%" manage.py migrate --noinput

:: Seed initial demo data if database is new
"%VENV_PY%" seed_demo_data.py

echo.
echo ========================================================
echo   ✅ Pulse v2 is ready!
echo   🌐 Web App:    http://127.0.0.1:8000
echo   🔑 Admin Panel: http://127.0.0.1:8000/admin/
echo   👤 Username:    demo
echo   🔒 Password:    demo1234
echo ========================================================
echo.
echo [INFO] Opening browser...
start http://127.0.0.1:8000

echo [INFO] Starting Django development server (Press Ctrl+C to stop)...
"%VENV_PY%" manage.py runserver 127.0.0.1:8000
pause
