@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "deploy.py" cd /d "c:\Users\Lenovo\WorkBuddy\20261021112446"
set PYTHONIOENCODING=utf-8

echo ==================================================
echo   Rubber Profit Dashboard - Auto Update
echo   (build - render - verify - publish)
echo ==================================================
echo.

"D:\Program Files\Python312\python.exe" deploy.py
set RC=%ERRORLEVEL%

echo.
if not "%RC%"=="0" (
  echo [FAILED] exit code %RC% - update aborted, nothing published.
  echo          Check the log above for the failing step.
) else (
  echo [OK] Published. GitHub Pages refreshes in 1-2 minutes.
  echo      https://hupeini7-crypto.github.io/rubber-profit-dashboard/
)

echo.
if /i "%~1"=="silent" goto :eof
pause
