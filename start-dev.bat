@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo.
echo === Resume Analyzer ===
echo API: http://127.0.0.1:8000   UI: http://127.0.0.1:5175  (if busy, Vite uses another port — check the UI window^)
echo MongoDB optional - API uses in-memory storage if Mongo is down.
echo.

if not exist "backend\.venv\Scripts\python.exe" (
  echo ERROR: Create the backend venv first:
  echo   cd backend
  echo   python -m venv .venv
  echo   .venv\Scripts\activate
  echo   pip install -r requirements.txt
  echo   python -m spacy download en_core_web_sm
  pause
  exit /b 1
)

if not exist "frontend\node_modules" (
  echo Installing frontend dependencies...
  pushd frontend
  call npm install
  popd
)

set "BACKEND_DIR=%~dp0backend"
set "FRONTEND_DIR=%~dp0frontend"

REM START /D sets working dir - required when path has spaces (e.g. Resume Analyzer)
start "resume-analyzer-api" /D "%BACKEND_DIR%" cmd /k ".venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
timeout /t 4 /nobreak >nul
start "resume-analyzer-ui" /D "%FRONTEND_DIR%" cmd /k "npm start"

echo.
echo Two windows should open. Wait until the UI shows "Local: http://..." then open:
echo   http://127.0.0.1:5175
echo If the page says connection failed, check the API window for Python errors.
echo.
pause
