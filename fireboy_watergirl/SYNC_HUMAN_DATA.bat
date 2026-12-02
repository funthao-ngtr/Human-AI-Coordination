@echo off
cd /d "%~dp0"
py -3 collect_human_data.py --sync-only
pause
