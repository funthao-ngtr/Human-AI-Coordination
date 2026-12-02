@echo off
cd /d "%~dp0"
py -3 -m pip install -r configs\task4\requirements-task4.txt pyinstaller
if errorlevel 1 goto fail
py -3 -m PyInstaller --noconfirm --onedir --console --name FireWaterCollector --add-data "game\levels;game\levels" --add-data "game\rewards\reward_config.yaml;game\rewards" collect_human_data.py
if errorlevel 1 goto fail
if exist configs\task4\collector.json copy /Y configs\task4\collector.json dist\FireWaterCollector\collector.json
if exist collector.json copy /Y collector.json dist\FireWaterCollector\collector.json
echo Built dist\FireWaterCollector. Distribute the whole folder, not only the EXE.
pause
exit /b 0
:fail
echo Build failed. Check the output above.
pause
exit /b 1
