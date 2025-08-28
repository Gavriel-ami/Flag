@echo off

set "CURRENT_DIR=%CD%"
echo Current directory: %CURRENT_DIR%

rem Define the arguments
set "TINDEX_VALUES=[1.75,1.8,1.85,1.9]"
set "HOURS_BACK_TO_TEST=6"
set "DT_VALUES=[0.0002,0.0003,0.0004,0.0005,0.0006,0.0007,0.0008,0.0009]"

cd /d "%CURRENT_DIR%\AmiMult\python_scripts\b_c_h"
python build_bc.py "%TINDEX_VALUES%" "%HOURS_BACK_TO_TEST%" "%DT_VALUES%"
