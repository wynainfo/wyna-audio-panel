@echo off
::
:: Start VLC with HTTP API for Wyna Audio Panel
:: Windows version
::

:: --- Configuration ---
if "%VLC_HTTP_PORT%"=="" set VLC_HTTP_PORT=8080
if "%VLC_HTTP_PASSWORD%"=="" set VLC_HTTP_PASSWORD=vlc

:: --- Find VLC ---
set VLC_BIN=

:: Check common install locations
where vlc >nul 2>&1 && set VLC_BIN=vlc && goto :found

if exist "C:\Program Files\VideoLAN\VLC\vlc.exe" (
    set "VLC_BIN=C:\Program Files\VideoLAN\VLC\vlc.exe"
    goto :found
)

if exist "C:\Program Files (x86)\VideoLAN\VLC\vlc.exe" (
    set "VLC_BIN=C:\Program Files (x86)\VideoLAN\VLC\vlc.exe"
    goto :found
)

:: Check user-specific install
if exist "%LOCALAPPDATA%\Programs\VideoLAN\VLC\vlc.exe" (
    set "VLC_BIN=%LOCALAPPDATA%\Programs\VideoLAN\VLC\vlc.exe"
    goto :found
)

:: Not found
echo ============================================
echo   ERROR: VLC media player not found!
echo ============================================
echo.
echo Install VLC on Windows:
echo.
echo   Download:  https://www.videolan.org/vlc/download-windows.html
echo   Winget:    winget install VideoLAN.VLC
echo   Choco:     choco install vlc
echo   Scoop:     scoop install vlc
echo.
pause
exit /b 1

:found

:: --- Windows always has a GUI ---
echo ============================================
echo   Wyna Audio Panel - VLC Server
echo ============================================
echo.
echo   HTTP API port:  %VLC_HTTP_PORT%
echo   Password:       %VLC_HTTP_PASSWORD%
echo   Mode:           GUI + HTTP
echo.
echo   Firewall: Make sure TCP port %VLC_HTTP_PORT% is open
echo   for inbound connections.
echo.
echo     netsh advfirewall firewall add rule name="VLC HTTP API" ^
echo       dir=in action=allow protocol=tcp localport=%VLC_HTTP_PORT%
echo.
echo Starting VLC...

"%VLC_BIN%" --extraintf http --http-port %VLC_HTTP_PORT% --http-password %VLC_HTTP_PASSWORD% %*
