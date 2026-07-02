@echo off
title SmartLearn — Compile Translations
color 0B

echo.
echo =====================================================
echo   SmartLearn — Compiling Language Translations
echo =====================================================
echo.

call venv\Scripts\activate.bat

echo Compiling French translations...
python manage.py compilemessages -l fr

echo Compiling English translations...
python manage.py compilemessages -l en

echo.
echo =====================================================
echo  Translations compiled!
echo  Restart the server to apply: python manage.py runserver
echo =====================================================
echo.
pause
