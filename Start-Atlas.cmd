@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set PYTHONUTF8=1
if /i "%~1"=="--check" (
  python -B atlas.py --check
  exit /b
)
echo Qury Atlas 1.0.0-rc.1 - default http://127.0.0.1:18861/
python -B atlas.py --open
if errorlevel 1 (
  echo Atlas needs Python 3.11+ and a free local port. See README.md.
  pause
  exit /b 1
)
endlocal
