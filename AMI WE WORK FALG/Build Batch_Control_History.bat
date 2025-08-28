@echo off

set "CURRENT_DIR=%CD%"
set "SRC_FILE=%CURRENT_DIR%\AmiMult\python_scripts\B_C_History-main\_Batch_Control_History_template.xlsx"
set "DEST_DIRECTORY=%CURRENT_DIR%"
set "NEW_FILE_NAME=Batch_Control_History.xlsx"

cd /d "%CURRENT_DIR%\AmiMult\python_scripts\B_C_History-main"
python get_time_runer_over4.py "%SRC_FILE%" "%DEST_DIRECTORY%" "%NEW_FILE_NAME%"

