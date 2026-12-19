@echo off
cd /d "%~dp0"
py -3 -c "import sys" >nul 2>&1
if %errorlevel%==0 (
  py -3 newton_usage.py %*
) else (
  python newton_usage.py %*
)
