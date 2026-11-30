@echo off
cd /d "%~dp0"
if not exist app.py (
  echo app.py is missing. Unzip the whole agent-app folder first, then run start.bat from inside it.
  pause
  exit /b 1
)
where python >nul 2>nul
if errorlevel 1 (
  echo Python is not installed. Get it from https://www.python.org/downloads/
  echo Tick "Add python.exe to PATH" during setup, then run start.bat again.
  pause
  exit /b 1
)
echo Starting Peep Bot. Keep this window open while you use it.
python app.py
if errorlevel 1 pause
