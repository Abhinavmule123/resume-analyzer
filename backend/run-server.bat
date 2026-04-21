@echo off
REM Run from repo root via start-dev.bat, or double-click from backend folder after venv setup.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Missing .venv - run: python -m venv .venv ^&^& pip install -r requirements.txt
  pause
  exit /b 1
)
echo Starting API at http://127.0.0.1:8000 ...
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
pause
