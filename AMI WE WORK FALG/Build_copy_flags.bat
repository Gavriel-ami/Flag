@echo off
set source="C:\AMI WE WORK FALG\AmiMult\python_scripts\flags_output.csv"
set destination_dir="C:\AMI WE WORK FALG\AmiMult\python_scripts"

python AmiMult\python_scripts\copy_flags.py %source% %destination_dir%
