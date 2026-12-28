@echo off
title CareerBridge Desktop
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (set PY=py) else (set PY=python)
%PY% --version >nul 2>nul
if errorlevel 1 (
  echo Python is not installed. Please install Python 3.9+ from https://www.python.org/downloads/
  echo And tick "Add Python to PATH" during setup.
  pause
  exit /b 1
)
%PY% -m pip install -q -r requirements.txt
%PY% main.py
if errorlevel 1 pause
