@echo off

REM Get the current directory of the batch file
set "CURRENT_DIR=%~dp0"

REM Set the filename to be passed to the Python script
set "filename=Batch_Control_History.xlsx"

REM Pass the filename to the Python script
python "%CURRENT_DIR%AmiMult\python_scripts\batch_tester.py" "%filename%"
pause