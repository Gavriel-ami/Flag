@echo off
echo Starting the batch process...

REM Run the first batch file and log only errors
call "build History - dynamic -4- - new.bat" 1>&2 2> build_history_log.txt
if %ERRORLEVEL% NEQ 0 (
    echo Error: build History - dynamic -4- - new.bat failed. See build_history_log.txt for details.
    pause
    exit /b %ERRORLEVEL%
)
echo First batch file completed.

REM Change directory if needed
cd /d "C:\AMI WE WORK HERE"

REM Run the second batch file and log only errors
call "1. AmimultClient_history.bat" 1>&2 2> amimultclient_log.txt
if %ERRORLEVEL% NEQ 0 (
    echo Error: 1. AmimultClient_history.bat failed. See amimultclient_log.txt for details.
	exit /b %ERRORLEVEL%
)
echo Second batch file completed.

REM Run the third batch file and log only errors
call "batch_percentage_calculation.bat" 1>&2 2> percentage_calculation_log.txt
if %ERRORLEVEL% NEQ 0 (
    echo Error: batch_percentage_calculation.bat failed. See percentage_calculation_log.txt for details.
    exit /b %ERRORLEVEL%
)

echo Third batch file completed.
call "find_and_process_latest_file.bat" < nul

echo Batch process completed.
