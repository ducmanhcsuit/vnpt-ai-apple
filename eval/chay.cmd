@echo off
rem Chay lai mot hay nhieu bai public roi so ket qua. Vi du: eval\chay.cmd d5.don-hang-b2b.s0101
setlocal enabledelayedexpansion
chcp 65001 >nul
set PYTHONUTF8=1
if "%~1"=="" (echo Cach dung: eval\chay.cmd ten-task [ten-task ...]& exit /b 2)
for /f %%t in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss"') do set JOB=%%t-tay
pushd "%~dp0.."
wsl -d Ubuntu-24.04 -u root bash eval/chay_mot_bai.sh %JOB% %*
if errorlevel 1 (echo Luot chay khong tron ven, ma loi !errorlevel!, xem thong bao o tren.& popd & exit /b 1)
python eval\trang_thai.py --so %JOB%
python eval\trang_thai.py --html docs\trang-thai-100-bai.html
popd
