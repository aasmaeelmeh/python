@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found at .venv\Scripts\python.exe
    pause
    exit /b 1
)

if not exist "backend_django\manage.py" (
    echo [ERROR] backend_django\manage.py not found
    pause
    exit /b 1
)

if not exist "desktop_pyqt\main.py" (
    echo [ERROR] desktop_pyqt\main.py not found
    pause
    exit /b 1
)

start "VoxSign Backend" cmd /k ""%~dp0.venv\Scripts\python.exe" backend_django\manage.py runserver 127.0.0.1:8000"
timeout /t 3 /nobreak >nul
start "VoxSign Desktop" cmd /k ""%~dp0.venv\Scripts\python.exe" desktop_pyqt\main.py"

echo VoxSign ecosystem launched successfully.
endlocal