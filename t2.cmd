@echo off
rem Goi track2 tren Windows voi Python o che do UTF-8 (tranh UnicodeDecodeError cp1252 khi doc de tieng Viet).
rem Dung: t2 doctor ^| t2 run -p tasks/examples/<task> -a oracle ^| ...
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
chcp 65001 >nul
"%~dp0.venv\Scripts\track2.exe" %*
