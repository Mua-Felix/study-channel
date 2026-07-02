@echo off
setlocal EnableDelayedExpansion
title SmartLearn Setup
color 0A

echo.
echo ============================================
echo   SmartLearn - Cameroon E-Learning Platform
echo   Complete Auto Setup
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found!
    echo.
    echo Please install Python first:
    echo 1. Go to python.org/downloads
    echo 2. Download Python
    echo 3. During install TICK the box "Add Python to PATH"
    echo 4. Then run this file again
    echo.
    pause
    exit /b 1
)

python --version
echo Python found - OK
echo.

REM Virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo Done
    echo.
)

REM Activate
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo Done
echo.

REM Install packages
echo Installing packages - please wait 3 to 5 minutes...
echo.
pip install django==4.2.7 --quiet
pip install python-decouple --quiet
pip install dj-database-url --quiet
pip install psycopg2-binary --quiet
pip install Pillow --quiet
pip install whitenoise --quiet
pip install channels==4.0.0 --quiet
pip install openpyxl --quiet
pip install anthropic==0.7.8 --quiet
pip install requests --quiet
pip install reportlab --quiet
echo.
echo Packages installed - OK
echo.

REM Create database folder
if not exist "database" mkdir database

REM Migrations
echo Setting up database tables...
python manage.py makemigrations --no-input 2>nul
python manage.py makemigrations accounts --no-input 2>nul
python manage.py makemigrations students --no-input 2>nul
python manage.py makemigrations parents --no-input 2>nul
python manage.py makemigrations lecturers --no-input 2>nul
python manage.py makemigrations courses --no-input 2>nul
python manage.py makemigrations attendance --no-input 2>nul
python manage.py makemigrations assignments --no-input 2>nul
python manage.py makemigrations examinations --no-input 2>nul
python manage.py makemigrations grading --no-input 2>nul
python manage.py makemigrations lms --no-input 2>nul
python manage.py makemigrations finance --no-input 2>nul
python manage.py makemigrations subscriptions --no-input 2>nul
python manage.py makemigrations communication --no-input 2>nul
python manage.py makemigrations notifications --no-input 2>nul
python manage.py makemigrations analytics --no-input 2>nul
python manage.py makemigrations ai_assistant --no-input 2>nul
python manage.py makemigrations administration --no-input 2>nul
python manage.py makemigrations live_classes --no-input 2>nul
python manage.py makemigrations marks --no-input 2>nul
python manage.py migrate --no-input
echo Database tables created - OK
echo.

REM Sample data
echo Loading sample users and data...
python setup.py
echo.

REM Static files
echo Collecting static files...
python manage.py collectstatic --no-input --clear 2>nul
echo Done
echo.

REM Create RUN.bat
echo @echo off > RUN.bat
echo title SmartLearn >> RUN.bat
echo call venv\Scripts\activate.bat >> RUN.bat
echo start http://127.0.0.1:8000 >> RUN.bat
echo python manage.py runserver >> RUN.bat
echo pause >> RUN.bat

echo.
echo ============================================
echo   SETUP COMPLETE - SmartLearn is ready!
echo ============================================
echo.
echo Login details:
echo   Admin    - username: admin      password: Admin@2024!
echo   Student  - username: felix_student  password: Student@2024!
echo   Lecturer - username: prof_ndongo    password: Lecturer@2024!
echo   Parent   - username: parent_mbeki   password: Parent@2024!
echo.
echo Starting server now...
echo Open browser at: http://127.0.0.1:8000
echo.
echo Press CTRL+C to stop the server when done
echo Next time just double-click RUN.bat
echo.
start http://127.0.0.1:8000
python manage.py runserver

pause
