@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul && (py -3 main_1.py) || (python main_1.py)
if errorlevel 1 pause
