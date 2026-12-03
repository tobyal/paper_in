@echo off
chcp 65001 >nul
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0sync_paper.ps1"
set "sync_exit=%errorlevel%"
echo.
if not "%sync_exit%"=="0" echo Sync failed. Read the error above before retrying.
pause
exit /b %sync_exit%
