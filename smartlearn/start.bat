@echo off
title SmartLearn — Cameroon E-Learning Platform
color 0A

echo.
echo =====================================================
echo    SmartLearn — Cameroon E-Learning Platform
echo    Powered by Django + PostgreSQL + Claude AI
echo =====================================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.10+ from python.org
    pause
    exit /b 1
)

:: Check if .env exists
if not exist ".env" (
    echo ERROR: .env file not found!
    echo Please copy .env.example to .env and fill in your settings.
    pause
    exit /b 1
)

:: Create virtual environment if it doesn't exist
if not exist "venv\" (
    echo [1/6] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment.
        pause
        exit /b 1
    )
)

:: Activate venv
echo [2/6] Activating virtual environment...
call venv\Scripts\activate.bat

:: Upgrade pip silently
python -m pip install --upgrade pip --quiet

:: Install dependencies
echo [3/6] Installing dependencies (this may take a minute first time)...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo ERROR: Failed to install dependencies. Check requirements.txt.
    pause
    exit /b 1
)

:: Detect DB type
echo [4/6] Setting up database...
python -c "from decouple import config; url=config('DATABASE_URL',default=''); print('POSTGRES' if url.startswith('postgres') else 'SQLITE')" > db_type.tmp 2>nul
set /p DB_TYPE=<db_type.tmp
del db_type.tmp 2>nul

if "%DB_TYPE%"=="POSTGRES" (
    echo      Using PostgreSQL — checking connection...
    python -c "import psycopg2; from decouple import config; import dj_database_url; d=dj_database_url.parse(config('DATABASE_URL')); psycopg2.connect(host=d['HOST'],dbname=d['NAME'],user=d['USER'],password=d['PASSWORD'],port=d['PORT']); print('      PostgreSQL connection OK!')" 2>nul
    if errorlevel 1 (
        echo.
        echo WARNING: Cannot connect to PostgreSQL!
        echo Please run setup_postgres.bat first, or check your DATABASE_URL in .env
        echo Falling back to SQLite for now...
        echo.
    )
) else (
    echo      Using SQLite (local development mode)
    if not exist "database\" mkdir database
)

:: Run migrations
echo      Running database migrations...
python manage.py makemigrations accounts students parents lecturers courses attendance assignments examinations grading lms finance subscriptions communication notifications analytics ai_assistant administration live_classes marks --no-input 2>nul
python manage.py migrate --no-input
if errorlevel 1 (
    echo ERROR: Migration failed. Check database settings in .env
    pause
    exit /b 1
)

:: Load sample data
echo [5/6] Loading sample data...
python setup.py

:: Collect static files
echo [6/7] Collecting static files...
python manage.py collectstatic --no-input --clear 2>nul

:: Compile translations
echo [7/7] Compiling language translations (FR/EN)...
python manage.py compilemessages -l fr 2>nul
python manage.py compilemessages -l en 2>nul

echo.
echo =====================================================
echo  SmartLearn is READY!
echo.
echo  Open your browser: http://127.0.0.1:8000
echo  Admin panel:       http://127.0.0.1:8000/admin/
echo.
echo  Login credentials:
echo    Admin    : admin / Admin@2024!
echo    Student  : felix_student / Student@2024!
echo    Lecturer : prof_ndongo / Lecturer@2024!
echo    Parent   : parent_mbeki / Parent@2024!
echo =====================================================
echo.

python manage.py runserver

pause
