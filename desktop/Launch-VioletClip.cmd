@echo off
title VioletClip - Launcher
cd /d "%~dp0"

where py >nul 2>&1
if %errorlevel%==0 (
    set "PY_CMD=py -3"
    set "PYW_CMD=pyw -3"
) else (
    set "PY_CMD=python"
    set "PYW_CMD=pythonw"
)

%PY_CMD% -c "import PySide6" >nul 2>&1
if not %errorlevel%==0 (
    echo Installing PySide6 for VioletClip...
    %PY_CMD% -m pip install --upgrade PySide6
    if not %errorlevel%==0 (
        echo Failed to install PySide6. Make sure Python 3 is installed and on PATH.
        pause
        exit /b 1
    )
)

start "" %PYW_CMD% "%~dp0violetclip.pyw"
