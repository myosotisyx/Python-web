@echo off
setlocal
cd /d "%~dp0"
set "PY=..\.venv\Scripts\python.exe"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
    echo Python environment missing. See README.md for setup instructions.
    pause
    exit /b 1
)
"%PY%" manage.py migrate --noinput
if errorlevel 1 goto failed
echo.
echo Home:  http://127.0.0.1:8000/
echo Admin: http://127.0.0.1:8000/admin/
echo Leave this window open. Press Ctrl+C to stop.
echo.
"%PY%" manage.py runserver 127.0.0.1:8000
if not errorlevel 1 exit /b 0
:failed
pause
exit /b 1
