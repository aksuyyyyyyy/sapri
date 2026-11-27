
@echo off
title SAPRI - Smart AI Notebook Environment

cd /d "%~dp0"

if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: SAPRI virtual environment tidak ditemukan.
    pause
    exit /b 1
)

call ".venv\Scripts\activate.bat"

cls

echo Starting SAPRI...
echo.

python main.py chat

echo.
echo SAPRI session ended.
pause
