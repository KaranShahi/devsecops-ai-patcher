@echo off
REM Restarts the copier if it ever exits. Double-click, or register with Task Scheduler (see README).
cd /d "%~dp0"
:loop
python main.py
echo Copier stopped (%date% %time%), restarting in 5s... >> trades.log
timeout /t 5 /nobreak >nul
goto loop
