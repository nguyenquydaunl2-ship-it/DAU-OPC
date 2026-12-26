@echo off
setlocal
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
title PCCC-QS-OPC menu
if not exist ".venv\Scripts\python.exe" goto chua_cai
".venv\Scripts\python.exe" my-opc-core\tools\menu.py
pause
exit /b 0
:chua_cai
echo Chua cai dat. Bam dup vao cai-dat.bat truoc.
pause
exit /b 1
