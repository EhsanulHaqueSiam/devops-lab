@echo off
setlocal
echo Starting the DevOps Lab installer...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %*
set EXITCODE=%ERRORLEVEL%
if not "%EXITCODE%"=="0" (
    echo.
    echo Installer exited with code %EXITCODE%.
    pause
    exit /b %EXITCODE%
)
echo.
pause
