@echo off
echo === Wyna Audio Panel - Build Script ===
echo.

if not exist venv (
    echo Virtual environment not found. Running setup first...
    echo.
    call setup\setup.bat
)

call venv\Scripts\activate
pip install pyinstaller >nul 2>&1

echo Building executable...
pyinstaller --onefile --name wyna-audio-panel --console --clean client/main.py

echo.
if exist dist\wyna-audio-panel.exe (
    echo Copying server scripts...
    xcopy /E /I /Y server dist\server >nul
    echo.
    echo Build successful: dist\
    echo   wyna-audio-panel.exe
    echo   server\
) else (
    echo Build failed. Check output above for errors.
)
pause
