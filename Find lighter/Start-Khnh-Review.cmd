@echo off
setlocal
set "REVIEW_ROOT=%~dp0.."
set "REVIEW_PYTHON=%REVIEW_ROOT%\object-detection-demo\.venv-gpu\Scripts\python.exe"
if not exist "%REVIEW_PYTHON%" (
    echo Could not find the project Python environment.
    pause
    exit /b 1
)
"%REVIEW_PYTHON%" "%REVIEW_ROOT%\Tools\review_khnh.py"
if errorlevel 1 pause
