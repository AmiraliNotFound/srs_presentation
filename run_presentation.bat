@echo off
setlocal
cd /d "%~dp0"
title Shock Response Spectrum (SRS) Presentation Deck

echo =========================================================================
echo   Shock Response Spectrum (SRS) - Interactive Presentation Deck
echo   Course: Mechanical Vibrations (Semester 5) - University of Tehran
echo =========================================================================
echo.

set "PY_CMD="

:: 1. Check for python
python --version >nul 2>&1
if not errorlevel 1 (
    set "PY_CMD=python"
    goto :START_SERVER
)

:: 2. Check for py launcher
py --version >nul 2>&1
if not errorlevel 1 (
    set "PY_CMD=py"
    goto :START_SERVER
)

:: 3. Check for python3
python3 --version >nul 2>&1
if not errorlevel 1 (
    set "PY_CMD=python3"
    goto :START_SERVER
)

:: Python not detected
echo [WARNING] Python executable was not found in system PATH.
echo Attempting direct browser launch via default file handler...
echo.
start "" "%~dp0presentation\index.html"
echo If videos do not stream smoothly without a local server, please install
echo Python from https://www.python.org/ (remember to check "Add Python to PATH").
echo.
pause
exit /b

:START_SERVER
if exist "server.py" (
    echo Launching high-performance video streaming server via %PY_CMD%...
    echo Browser will open automatically at http://localhost:8000/presentation/index.html
    echo.
    %PY_CMD% server.py 8000
    goto :END
)

echo Launching standard HTTP presentation server at http://localhost:8000 ...
start "" "http://localhost:8000/presentation/index.html"
%PY_CMD% -m http.server 8000

:END
echo.
echo Server stopped.
pause
