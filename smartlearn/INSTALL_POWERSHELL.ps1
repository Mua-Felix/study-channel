# SmartLearn Setup Script (PowerShell version)
# Use this if INSTALL.bat closes immediately

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "  SmartLearn - Cameroon E-Learning Platform" -ForegroundColor Green
Write-Host "  PowerShell Setup Script" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""

# Step 1: Check Python
Write-Host "[1/7] Checking Python..." -ForegroundColor Cyan
try {
    $pyver = python --version 2>&1
    Write-Host "      $pyver - OK" -ForegroundColor Green
} catch {
    Write-Host "      ERROR: Python not found!" -ForegroundColor Red
    Write-Host "      Please install from python.org/downloads" -ForegroundColor Yellow
    Write-Host "      Make sure to check ADD TO PATH during install" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit
}

# Step 2: Virtual environment
Write-Host ""
Write-Host "[2/7] Setting up virtual environment..." -ForegroundColor Cyan
if (-not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "      Created OK" -ForegroundColor Green
} else {
    Write-Host "      Already exists - skipping" -ForegroundColor Green
}

# Step 3: Activate
Write-Host ""
Write-Host "[3/7] Activating virtual environment..." -ForegroundColor Cyan
& "venv\Scripts\Activate.ps1"
Write-Host "      Activated OK" -ForegroundColor Green

# Step 4: Install packages
Write-Host ""
Write-Host "[4/7] Installing packages (3-5 minutes)..." -ForegroundColor Cyan
Write-Host "      Please wait - do not close this window" -ForegroundColor Yellow
Write-Host ""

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

Write-Host "      All packages installed OK" -ForegroundColor Green

# Step 5: Database
Write-Host ""
Write-Host "[5/7] Creating database tables..." -ForegroundColor Cyan

if (-not (Test-Path "database")) { New-Item -ItemType Directory -Name "database" }

$apps = @("accounts","students","parents","lecturers","courses","attendance",
          "assignments","examinations","grading","lms","finance","subscriptions",
          "communication","notifications","analytics","ai_assistant",
          "administration","live_classes","marks")

foreach ($app in $apps) {
    python manage.py makemigrations $app --no-input 2>$null
}

python manage.py migrate --no-input
Write-Host "      Database ready OK" -ForegroundColor Green

# Step 6: Sample data
Write-Host ""
Write-Host "[6/7] Loading sample users..." -ForegroundColor Cyan
python setup.py

# Step 7: Static files
Write-Host ""
Write-Host "[7/7] Collecting static files..." -ForegroundColor Cyan
python manage.py collectstatic --no-input --clear 2>$null
Write-Host "      Done" -ForegroundColor Green

# Done!
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "  SETUP COMPLETE!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "  Login details:" -ForegroundColor White
Write-Host "  Admin:    admin / Admin@2024!" -ForegroundColor Yellow
Write-Host "  Student:  felix_student / Student@2024!" -ForegroundColor Yellow
Write-Host "  Lecturer: prof_ndongo / Lecturer@2024!" -ForegroundColor Yellow
Write-Host "  Parent:   parent_mbeki / Parent@2024!" -ForegroundColor Yellow
Write-Host ""
Write-Host "  Starting server..." -ForegroundColor Cyan
Write-Host "  Browser will open at: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host ""

Start-Process "http://127.0.0.1:8000"
python manage.py runserver
