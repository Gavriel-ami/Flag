@echo off
rem Call the first batch file and wait for it to finish
call Build_copy_flags.bat

rem Call the second batch file located in the same directory as this batch file
call "%~dp0flag_view.bat"
pause