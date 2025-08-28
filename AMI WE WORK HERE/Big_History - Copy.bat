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
    pause
    exit /b %ERRORLEVEL%
)
echo Second batch file completed.

REM Run the third batch file and log only errors
call "batch_percentage_calculation.bat" 1>&2 2> percentage_calculation_log.txt
if %ERRORLEVEL% NEQ 0 (
    echo Error: batch_percentage_calculation.bat failed. See percentage_calculation_log.txt for details.
    pause
    exit /b %ERRORLEVEL%
)
@echo off
REM Step 1: Find the most recent file in the "percentage_result" folder
FOR /F "delims=" %%i IN ('dir /b /a-d /t:c /od "percentage_result"') DO SET a=%%i

REM Step 2: Update the file (you may call another script to do this, or use any update mechanism)
REM For example, suppose there's a Python script called "update_file.py" that updates the file:
python update_file.py "percentage_result\%a%"

REM Step 3: Send the updated file to Google Drive using the Node.js script
node "AmiMult\copy_batch_controller_to_G-DRIVE\copyBatchControllerToGoogleDrive.js" "percentage_result\%a%"

REM Optional: Add logging to verify the execution
echo Update and transfer completed at %date% %time% >> update_log.txt


echo Third batch file completed.

echo Batch process completed.
