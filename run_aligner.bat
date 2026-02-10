@echo off
setlocal
set "SCRIPT_DIR=%~dp0"

:: Add local FFMPEG to PATH
set "PATH=%SCRIPT_DIR%ffmpeg_bin;%PATH%"

python "%SCRIPT_DIR%aligner.py" %*
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Execution failed. Please check the errors above.
    pause
)
endlocal
