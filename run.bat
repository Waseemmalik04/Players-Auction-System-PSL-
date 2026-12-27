@echo off
title PSL Players Auction System
cd /d %~dp0
echo %~dp0 | findstr /I "\\Temp\\Rar" >nul
if not errorlevel 1 (
  echo.
  echo ERROR: You are running this from inside the ZIP file. Extract the ZIP first.
  echo Right-click the ZIP, choose Extract All, then run run.bat inside the extracted PSL-Players-Auction folder.
  echo.
  pause
  exit /b 1
)
setlocal EnableDelayedExpansion
REM First run: installs Python + Node.js if missing (winget), venv, packages, node_modules.
REM Later runs: no installation, Chrome opens when the website is ready.
where python >nul 2>nul
if errorlevel 1 (
  echo Python is not installed. Installing it now for the first run, keep the internet on...
  where winget >nul 2>nul
  if errorlevel 1 (
    echo winget was not found. Install Python from the page opening now and tick "Add Python to PATH":
    start https://www.python.org/downloads/
    pause
    exit /b 1
  )
  winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
  set "PATH=%PATH%;%LOCALAPPDATA%\Programs\Python\Python312\;%LOCALAPPDATA%\Programs\Python\Python312\Scripts\;C:\Program Files\Python312\;C:\Program Files\Python312\Scripts\"
)
where python >nul 2>nul
if errorlevel 1 (
  echo Python is installed. Close this window and run run.bat again.
  pause
  exit /b 0
)
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js is not installed. Installing it now for the first run, keep the internet on...
  where winget >nul 2>nul
  if errorlevel 1 (
    echo winget was not found. Install Node.js from the page opening now:
    start https://nodejs.org/
    pause
    exit /b 1
  )
  winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
  set "PATH=%PATH%;C:\Program Files\nodejs\"
)
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js is installed. Close this window and run run.bat again.
  pause
  exit /b 0
)
where npm >nul 2>nul
if errorlevel 1 set "PATH=%PATH%;C:\Program Files\nodejs\"
if not exist backend\.venv\Scripts\python.exe (
  echo First run: creating the Python environment...
  python -m venv backend\.venv
  call backend\.venv\Scripts\activate.bat
  echo First run: installing Python packages...
  python -m pip install -r requirements.txt
) else (
  call backend\.venv\Scripts\activate.bat
  python -c "import fastapi, uvicorn" >nul 2>nul || python -m pip install -r requirements.txt
)
if not exist frontend\node_modules (
  echo First run: installing Node files...
  pushd frontend
  call npm install
  popd
)

echo Starting PSL Players Auction System...
start "PSL Backend" cmd /k "cd /d %~dp0backend && call .venv\Scripts\activate.bat && uvicorn main:app --host 127.0.0.1 --port 8000"
start "PSL Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"
echo Waiting for the website to be ready...
set READY=0
for /l %%i in (1,1,40) do (
  powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5173 -TimeoutSec 2 | Out-Null; exit 0 } catch { exit 1 }" >nul 2>nul
  if not errorlevel 1 (
    set READY=1
    goto :open_chrome
  )
  timeout /t 2 /nobreak >nul
)
:open_chrome
if "!READY!"=="0" echo The website is not ready yet. Check the Frontend window, or refresh Chrome after a short wait.
start chrome http://localhost:5173 2>nul || start http://localhost:5173
echo Done: http://localhost:5173
echo To stop, close the Backend and Frontend windows, or run stop.bat.
timeout /t 2 /nobreak >nul
exit /b 0
