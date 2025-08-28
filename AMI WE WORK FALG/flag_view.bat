@echo off
REM ===============================================
REM Batch File to Run Python Script with Arguments
REM ===============================================

REM Define the input CSV path
SET INPUT_CSV="AmiMult\python_scripts\flags_output_new.csv"
SET HOURS_BACK="6"


REM Display the paths being used
echo Input CSV Path: %INPUT_CSV%

REM Run the Python script with the specified arguments
python AmiMult\python_scripts\flags_cleaner\clean_flag.py %INPUT_CSV% %HOURS_BACK%

REM Pause at the end to keep the command prompt window open
