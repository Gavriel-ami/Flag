call "1 Batch Controller Prepare.bat" < nul
call "1. AmimultClient.bat" < nul

FOR /F "delims=" %%i IN ('dir /b /ad-h /t:c /od') DO SET a=%%i
echo Most recent subfolder: %a%

#node copyBatchControllerToGoogleDrive.js %a%
#xcopy %a% X:\Ami multe client\runs\%a% /E /y

#call move_and_filter_folders_args.bat
#call Find_flag_RUNER.bat

exit 