@echo off
rem Double-click to install the Arabic localization for Spiritfarer.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-SpiritfarerArabic.ps1" %*
echo.
pause
