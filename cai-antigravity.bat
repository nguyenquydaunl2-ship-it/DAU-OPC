@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title Cai Antigravity CLI cho PCCC-QS-OPC
echo Phan mem nay cua Google, dung de tu dong kiem tra cheo ho so.
echo Trang chinh thuc: https://antigravity.google/product/antigravity-cli
echo.
echo [1/2] Tai va cai Antigravity CLI
echo      Dang tai, man hinh se dung yen vai phut. Dung dong cua so nay.
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://antigravity.google/cli/install.ps1 | iex"
if errorlevel 1 goto loi
set "PATH=%LOCALAPPDATA%\agy\bin;%PATH%"
where agy >nul 2>nul
if errorlevel 1 goto mo_lai
echo.
echo [2/2] Dang nhap Google. Trinh duyet se mo ra, chi can lam mot lan.
call agy login
if errorlevel 1 goto loi
echo.
echo XONG. Dong OPC.bat dang chay (neu co) roi mo lai.
echo.
echo QUAN TRONG truoc khi gui ho so that:
echo  Go lenh  agy  roi go  /config  va chuyen "Enable Telemetry" sang off,
echo  de Google khong dung ho so cua ban vao viec cai thien san pham.
pause
exit /b 0
:mo_lai
echo.
echo Da cai xong nhung Windows chua nhan lenh agy.
echo Dong cua so nay, bam dup lai cai-antigravity.bat de dang nhap.
pause
exit /b 1
:loi
echo.
echo CO LOI. Chup man hinh nay gui cho Claude de xu ly.
pause
exit /b 1
