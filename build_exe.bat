@echo off
title Build CareerBridge.exe
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (set PY=py) else (set PY=python)
%PY% -m pip install -q -r requirements.txt pyinstaller
%PY% -m PyInstaller --noconfirm --clean --onefile --noconsole --name CareerBridge --collect-all customtkinter --add-data "theme.json;." main.py
if errorlevel 1 (echo Build failed. & pause & exit /b 1)
echo.
echo Done: dist\CareerBridge.exe  (the database file is created next to the .exe)
pause
