@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (set "PY=python") else (set "PY=py -3")
%PY% -c "import yaml; import PIL; import pillow_heif" >nul 2>nul
if errorlevel 1 (
  echo Installing Atelier dependencies - first launch only...
  %PY% -m pip install --user -r requirements.txt
  if errorlevel 1 (pause & exit /b 1)
)
%PY% server.py
pause
