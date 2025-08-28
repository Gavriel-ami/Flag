@echo off
REM Save the current directory
set "current_dir=%~dp0"

REM Change directory to where the Python script is located
cd /d "%current_dir%AmiMult\python_scripts"

REM Run the Python script
python find_flag.py

REM Change back to the original directory
cd /d "%current_dir%"

REM Pause to see the output (optional)
pause
