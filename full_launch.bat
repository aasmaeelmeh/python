@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found: .venv\Scripts\python.exe
    pause
    exit /b 1
)

start "VoxSign Backend" cmd /k ""%~dp0.venv\Scripts\python.exe" manage.py runserver"
timeout /t 2 /nobreak >nul
start "VoxSign UI" cmd /k ""%~dp0.venv\Scripts\python.exe" main.py"

echo Both applications launched.
endlocal