@echo off
setlocal
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
if not exist "my-opc-core\requirements.txt" goto thieu_thu_muc
title PCCC-QS-OPC
if not exist ".venv\Scripts\python.exe" goto chua_cai
".venv\Scripts\python.exe" my-opc-core\tools\trung_tam.py
pause
exit /b 0
:chua_cai
echo Chua cai dat. Bam dup vao cai-dat.bat truoc.
pause
exit /b 1
:thieu_thu_muc
echo Khong thay thu muc my-opc-core nam canh file nay.
echo Dang chay tai: "%CD%"
echo Neu ban mo file ngay trong file ZIP: dong lai, bam chuot phai vao file ZIP,
echo chon "Extract All...", roi mo thu muc vua giai nen va bam dup lai file nay.
echo Khong chep rieng file .bat ra cho khac.
pause
exit /b 1
