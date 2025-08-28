@echo off
REM ===============================================
REM Batch File to Run Python Script with Arguments
REM ===============================================

REM Define the input CSV path
SET INPUT_CSV="./flags_output_new.csv"


REM Display the paths being used
echo Input CSV Path: %INPUT_CSV%

REM Run the Python script with the specified arguments
python AmiMult\python_scripts\flags_cleaner\clean_flag.py %INPUT_CSV% 

REM Pause at the end to keep the command prompt window open
pause
