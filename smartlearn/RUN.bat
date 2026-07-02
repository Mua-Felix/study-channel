@echo off
title SmartLearn
color 0A

echo.
echo ============================================
echo   SmartLearn - Cameroon E-Learning Platform
echo ============================================
echo.

if not exist "venv" (
    echo ERROR: Setup not done yet!
    echo Please run INSTALL.bat first
    echo.
    pause
    exit /b
)

call venv\Scripts\activate.bat
echo Starting server...
echo Browser will open at: http://127.0.0.1:8000
echo Press CTRL+C to stop
echo.
start http://127.0.0.1:8000
python manage.py runserver

pause
