@echo off
chcp 65001 >nul
title Qishui Music Auto Script
cd /d "%~dp0"
set "PATH=%~dp0;%PATH%"

echo Starting...
echo.

echo [1/3] Python interpreter:
python -c "import sys; print('      ' + sys.executable)"
if errorlevel 1 (
    echo.
    echo [ERROR] Python not found in PATH.
    echo         Install Python 3.9+ and make sure "python" works in cmd.
    echo.
    pause
    exit /b 1
)

echo.
echo [2/3] Checking dependencies...
python -c "import cv2, numpy, rapidocr_onnxruntime" >nul 2>&1
if errorlevel 1 (
    echo       MISSING. Install them with:
    echo           python -m pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)
echo       OK

echo.
echo [3/3] Checking adb device...
adb devices
echo.
echo Starting script... ^(Ctrl+C to stop^)
echo.
python -u qishui_auto.py
pause
