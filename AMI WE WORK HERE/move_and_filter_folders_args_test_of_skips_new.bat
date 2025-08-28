@echo off
setlocal

rem Set the default destination path
set "DESTINATION_PATH=C:\Users\Owner\Documents\old_runs"

rem Navigate to the python_scripts directory
cd /d "%~dp0AmiMult\python_scripts"

rem Run the Python script with the default destination path
python move_and_filter_folders_with_skips_new.py "%DESTINATION_PATH%"

endlocal
pause
