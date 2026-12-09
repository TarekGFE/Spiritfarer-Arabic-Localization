@echo off
rem Double-click to remove the Arabic localization from Spiritfarer.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Uninstall-SpiritfarerArabic.ps1" %*
echo.
pause
