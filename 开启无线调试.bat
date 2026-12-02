@echo off
chcp 65001 >nul
title Enable Wireless ADB
cd /d "%~dp0"
set "PATH=%~dp0;%PATH%"
python -u "开启无线调试.py"
