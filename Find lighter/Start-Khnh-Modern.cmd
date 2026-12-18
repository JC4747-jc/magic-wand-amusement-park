@echo off
setlocal
cd /d "%~dp0.."
set "PYTHON=object-detection-demo\.venv-gpu\Scripts\python.exe"
if not exist "%PYTHON%" (
    echo Could not find the project Python environment.
    pause
    exit /b 1
)
"%PYTHON%" -B Tools\review_khnh_modern.py
if errorlevel 1 pause
