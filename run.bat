@echo off

if not exist venv (
    echo Virtual environment not found. Running setup first...
    echo.
    call setup\setup.bat
)

call venv\Scripts\activate
python client\main.py
