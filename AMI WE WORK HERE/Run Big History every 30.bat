@echo off
REM Run the first batch file
call "build History - dynamic -4- - new.bat" < nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: build History - dynamic -4- - new.bat failed.
    pause
    exit /b %ERRORLEVEL%
)

REM Optionally change the directory to where the second batch file is located
cd /d "C:\projects\AMI WE WORK HERE"

REM Run the second batch file
call "1. AmimultClient_history.bat" < nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: 1. AmimultClient_history.bat failed.
    pause
    exit /b %ERRORLEVEL%
)

REM End of script
