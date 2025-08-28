@echo off
echo Starting the batch process...

REM Run the first batch file and log output
call "build History - dynamic -4- - new.bat" > build_history_log.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Error: build History - dynamic -4- - new.bat failed. See build_history_log.txt for details.
    pause
    exit /b %ERRORLEVEL%
)
echo First batch file completed.

REM Change directory if needed
cd /d "C:\projects\AMI WE WORK HERE"

REM Run the second batch file and log output
call "1. AmimultClient_history.bat" > amimultclient_log.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Error: 1. AmimultClient_history.bat failed. See amimultclient_log.txt for details.
    pause
    exit /b %ERRORLEVEL%
)
echo Second batch file completed.

REM Run the third batch file with special characters and log output
call "batch_percentage_calculation.bat" > percentage_calculation_log.txt 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Error: batch_percentage_calculation.bat failed. See percentage_calculation_log.txt for details.
    pause
    exit /b %ERRORLEVEL%
)
echo Third batch file completed.

echo Batch process completed.

