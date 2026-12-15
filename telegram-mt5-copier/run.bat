@echo off
REM Restarts the copier if it ever exits. Double-click, or register with Task Scheduler (see README).
REM Exit code 78 = configuration error (bad .env, no Telegram login, netting account...): do NOT loop.
cd /d "%~dp0"
:loop
python main.py
if %errorlevel%==78 (
    echo Configuration error, not restarting. See trades.log. >> trades.log
    echo Configuration error - fix .env / login, then run again. See trades.log.
    pause
    exit /b 78
)
echo Copier stopped (%date% %time%), restarting in 5s... >> trades.log
timeout /t 5 /nobreak >nul
goto loop
