call "Copy_AmimultClient .bat" < nul

call "1 Batch Controller Prepare.bat" < nul

call "1. AmimultClient.bat" < nul
node .\AmiMult\snapshotUpload\main.js Batch_Control.xlsx

FOR /F "delims=" %%i IN ('dir /b /ad-h /t:c /od') DO SET a=%%i

node "AmiMult\copy_batch_controller_to_G-DRIVE\copyBatchControllerToGoogleDrive.js" %a%

call "move_and_filter_folders.bat" < nul

call "RUN_FIND_flag.bat" < nul
if exist view_daily_flags.bat (
    call view_daily_flags.bat
) else (
    echo view_daily_flags.bat not found
)

if exist DT_sequencs.bat (
    call DT_sequencs.bat
) else (
    echo DT_sequencs.bat not found
)

if exist Email_Test_Batch_Control.bat (
    call Email_Test_Batch_Control.bat
) else (
    echo Email_Test_Batch_Control.bat not found
)

exit