@echo off
setlocal
REM DevOps Learning Lab — Windows Command Prompt / Double-Click Installer
echo Starting DevOps Learning Lab installer...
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
