@echo off
cd /d "%~dp0"
py -3 collect_human_data.py
if errorlevel 1 pause
