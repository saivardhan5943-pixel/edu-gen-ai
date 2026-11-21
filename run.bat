@echo off
title EduGenius AI - Intelligent Personalized Learning Platform
echo ========================================================
echo   Starting EduGenius AI Platform...
echo ========================================================
echo.

set PYTHON_PATH="C:\Users\Hp\AppData\Local\Programs\Python\Python313\python.exe"

if exist %PYTHON_PATH% (
    %PYTHON_PATH% -m streamlit run app.py
) else (
    python -m streamlit run app.py
)

pause
