@echo off
title SKAI-DASH Launcher

echo.
echo ============================================================
echo                SKAI-DASH Application Launcher
echo ============================================================
echo.

REM Use Python launcher
python launch.py %*

if errorlevel 1 (
    echo.
    echo SKAI-DASH application encountered an error.
    pause
    exit /b 1
)

echo.
echo SKAI-DASH application has stopped.
pause