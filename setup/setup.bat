@echo off

cd /d "%~dp0\.."

echo === Wyna Audio Panel - Setup ===
echo.

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: python is not installed.
    echo Download it from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Creating virtual environment...
python -m venv venv

echo Installing dependencies...
venv\Scripts\pip install -r requirements.txt

echo.
echo Setup complete!
