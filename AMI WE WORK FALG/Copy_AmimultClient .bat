@echo off
REM Change to the directory of the batch file
cd /d "%~dp0"

REM Use absolute path to the Python script if needed
python "C:\AMI WE WORK FALG\AmiMult\python_scripts\ami_client_bat\copy_bat.py" "C:\AMI WE WORK FALG\AmiMult\python_scripts\ami_client_bat\Batch_Control.xlsx" "C:\AMI WE WORK FALG"

pause
