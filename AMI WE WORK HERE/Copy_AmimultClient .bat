@echo off
REM Change to the directory of the batch file
cd /d "%~dp0"

REM Use absolute path to the Python script if needed
python AmiMult\python_scripts\ami_client_bat\copy_bat.py "AmiMult\python_scripts\ami_client_bat\1. AmimultClient.bat" "C:\projects\AMI WE WORK HERE"

pause
