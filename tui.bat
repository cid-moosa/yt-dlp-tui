@echo off
title YT-DLP Neon Dashboard
color 0A
cls

:: ── Locate app.py next to this .bat file ─────────────────────────────────────
cd /d "%~dp0"

echo.
echo  ============================================================
echo    YT-DLP Neon Dashboard
echo  ============================================================
echo.

:: ── Sanity check: is Python available? ───────────────────────────────────────
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  [ERROR]  Python not found.
    echo.
    echo  Please run setup_requirements.bat first, then try again.
    echo.
    pause
    exit /b 1
)

:: ── Sanity check: does app.py exist? ─────────────────────────────────────────
if not exist "app.py" (
    echo  [ERROR]  app.py was not found in this folder:
    echo  %~dp0
    echo.
    echo  Make sure launch_downloader.bat and app.py are in the same folder.
    echo.
    pause
    exit /b 1
)

echo  Starting app...
echo.

:: ── Launch the TUI ───────────────────────────────────────────────────────────
python app.py

:: ── Keep window open on crash so the user can read the error ─────────────────
echo.
echo  ============================================================
if %errorlevel% neq 0 (
    echo    [!]  The app exited with an error  (code %errorlevel%)
    echo.
    echo    Read the message above to diagnose the problem.
    echo    Common fixes:
    echo      - Run setup_requirements.bat to reinstall libraries
    echo      - Install FFmpeg if you see audio/merge errors
    echo        ^> https://www.gyan.dev/ffmpeg/builds/
) else (
    echo    Session ended.  See you next time!
)
echo  ============================================================
echo.
pause
