@echo off
setlocal
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
if not exist "my-opc-core\requirements.txt" goto thieu_thu_muc
title Cai dat PCCC-QS-OPC
set "PY="
py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul && set "PY=python"
if not defined PY goto thieu_python
echo [1/4] Tao moi truong rieng trong thu muc .venv
if not exist ".venv\Scripts\python.exe" %PY% -m venv .venv
if errorlevel 1 goto loi
echo [2/4] Cai thu vien mien phi: openpyxl, ezdxf, PyYAML, python-pptx
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r my-opc-core\requirements.txt
if errorlevel 1 goto loi
echo [3/4] Bat lop chan don gia truoc khi commit
where git >nul 2>nul
if errorlevel 1 goto bo_qua_git
if not exist ".git" goto bo_qua_git
git config core.hooksPath my-opc-core/hooks
if errorlevel 1 goto loi
goto kiem_thu
:bo_qua_git
echo      Bo qua: may khong co Git hoac thu muc nay khong phai kho Git.
:kiem_thu
echo [4/4] Chay bai kiem thu
".venv\Scripts\python.exe" my-opc-core\tools\khoi_phuc.py
if errorlevel 1 goto loi
".venv\Scripts\python.exe" my-opc-core\evals\chay_eval.py
if errorlevel 1 goto loi_kiem_thu
echo.
echo CAI DAT XONG. Bam dup vao OPC.bat de su dung.
pause
exit /b 0
:loi_kiem_thu
echo.
echo DA CAI XONG, nhung co bai kiem thu chua dat, xem phan CHI TIET LOI o tren.
echo Van mo duoc OPC.bat. Chup man hinh nay gui cho Claude de xu ly.
pause
exit /b 1
:thieu_python
echo Chua co Python 3.11 tro len.
echo Tai tai https://www.python.org/downloads/ va danh dau "Add python.exe to PATH" khi cai.
echo Cai xong, bam dup lai file nay.
pause
exit /b 1
:loi
echo.
echo CO LOI. Chup man hinh nay gui cho Claude de xu ly.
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
