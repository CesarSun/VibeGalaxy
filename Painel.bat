@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
  echo Falta a pasta .venv do projeto. Veja o README.
  pause
  exit /b 1
)
start "" ".venv\Scripts\pythonw.exe" "scripts\painel.py"
