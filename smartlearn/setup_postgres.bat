@echo off
title SmartLearn — PostgreSQL Setup
color 0B

echo.
echo =====================================================
echo   SmartLearn — PostgreSQL Database Setup
echo   Cameroon E-Learning Platform
echo =====================================================
echo.
echo This script will create the PostgreSQL database
echo and user for SmartLearn.
echo.
echo REQUIREMENTS:
echo   - PostgreSQL must be installed and running
echo   - You will be prompted for the postgres admin password
echo.
echo Default credentials that will be created:
echo   Database : smartlearn_db
echo   User     : smartlearn_user
echo   Password : smartlearn_pass
echo.
pause

echo.
echo [1/4] Creating database user...
psql -U postgres -c "CREATE USER smartlearn_user WITH PASSWORD 'smartlearn_pass';" 2>nul || echo User may already exist, continuing...

echo.
echo [2/4] Creating database...
psql -U postgres -c "CREATE DATABASE smartlearn_db OWNER smartlearn_user;" 2>nul || echo Database may already exist, continuing...

echo.
echo [3/4] Granting privileges...
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE smartlearn_db TO smartlearn_user;"
psql -U postgres -c "ALTER USER smartlearn_user CREATEDB;"

echo.
echo [4/4] Testing connection...
psql -U smartlearn_user -d smartlearn_db -c "SELECT version();" 2>nul

echo.
echo =====================================================
echo  PostgreSQL setup complete!
echo.
echo  DATABASE_URL to use in .env:
echo  postgres://smartlearn_user:smartlearn_pass@localhost:5432/smartlearn_db
echo.
echo  Next step: Run start.bat
echo =====================================================
echo.
pause
