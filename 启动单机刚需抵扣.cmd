@echo off
cd /d "%~dp0"
python -B tools\start_itf.py --receipts
if errorlevel 1 pause
