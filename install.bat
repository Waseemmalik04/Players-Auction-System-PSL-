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

echo Installation complete. Now run run.bat.
pause
exit /b 0
