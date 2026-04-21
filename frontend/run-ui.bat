@echo off
cd /d "%~dp0"
if not exist "node_modules" (
  echo Running npm install...
  call npm install
)
echo Starting UI at http://127.0.0.1:5175 ...
call npm start
pause
