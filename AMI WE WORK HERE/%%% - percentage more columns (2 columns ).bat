@echo off
cd /d "%~dp0"
python AmiMult\python_scripts\percentage\percentage_more_columns.py "Batch_Control_History.xlsx" "TruePriceOnPredx2DirectionColumn,start to end with Bump diriction"
pause
