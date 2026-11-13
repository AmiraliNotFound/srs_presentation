@echo off
setlocal
echo =========================================================================
echo Starting Shock Response Spectrum (SRS) Presentation Deck...
echo Course: Mechanical Vibrations - University of Tehran
echo =========================================================================

:: Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python is not installed or not found in system PATH!
    echo Attempting direct browser launch via local HTML file...
    start "" "%~dp0presentation\index.html"
    pause
    exit /b
)

:: Prefer high-performance Range-capable server.py if present, fallback to http.server
if exist "%~dp0server.py" (
    echo Launching high-performance video streaming server (server.py)...
    python "%~dp0server.py" 8000
) else (
    echo Launching fallback local presentation server at http://localhost:8000 ...
    start "" "http://localhost:8000/presentation/index.html"
    python -m http.server 8000
)

pause
