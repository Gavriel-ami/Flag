@echo off
REM Name: find_and_copy_latest_file.bat
REM Purpose: Find the most recently updated file in "percentage_results" folder, then copy it to "G:\My Drive\1\statistics".

echo Locating the most recently updated file in "percentage_results" folder...

REM Define the full "percentage_results" folder path and target folder path
set source_folder=C:\AMI WE WORK HERE\percentage_results
set target_folder=G:\My Drive\1\statistics

REM Navigate to the "percentage_results" folder
cd /d "%source_folder%"
if %ERRORLEVEL% NEQ 0 (
    echo Error: Folder "%source_folder%" does not exist.
    pause
    exit /b %ERRORLEVEL%
)

REM Find the most recently updated file (sorted by creation date, latest first)
FOR /F "delims=" %%i IN ('dir /b /a-d /t:w /od') DO SET recent_file=%%i

REM Check if a file was found
if "%recent_file%"=="" (
    echo Error: No files found in the folder "%source_folder%".
    pause
    exit /b 1
)

echo Found the most recently updated file: %recent_file%

REM Get the last modification time of the most recently updated file
for %%f in ("%recent_file%") do set file_time=%%~tf
echo Last updated: %file_time%

REM Print the source and target paths for debugging
echo Source File: "%source_folder%\%recent_file%"
echo Target Path: "%target_folder%\%recent_file%"

REM Check if the target folder exists and create it if it doesn't
echo Checking target folder existence: "%target_folder%"
if not exist "%target_folder%" (
    echo Target folder "%target_folder%" does not exist, creating it...
    mkdir "%target_folder%"
)

REM Check if the target folder exists after creation attempt
if not exist "%target_folder%" (
    echo Error: Target folder still not found "%target_folder%".
    pause
    exit /b 1
)

REM Verify that the file exists before attempting to copy
if not exist "%source_folder%\%recent_file%" (
    echo Error: Source file "%source_folder%\%recent_file%" does not exist.
    pause
    exit /b 1
)

REM Try to copy the file
echo Attempting to copy "%recent_file%"...
copy "%source_folder%\%recent_file%" "%target_folder%\%recent_file%"

REM Check if the copy was successful
if %ERRORLEVEL% NEQ 0 (
    echo Error: Failed to copy the file "%recent_file%" to "%target_folder%".
    pause
    exit /b %ERRORLEVEL%
)

echo File "%recent_file%" copied successfully to "%target_folder%".

