@echo off
title VioletClip - Toggle Windows Startup
set "STARTUP_LNK=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\VioletClip.lnk"

if exist "%STARTUP_LNK%" (
    del /f /q "%STARTUP_LNK%"
    echo Removed VioletClip from Windows Startup.
) else (
    powershell -NoProfile -ExecutionPolicy Bypass -Command "$ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut('%STARTUP_LNK%'); $s.TargetPath = '%~dp0Launch-VioletClip.cmd'; $s.WorkingDirectory = '%~dp0'; $s.IconLocation = '%~dp0violetclip.ico,0'; $s.WindowStyle = 7; $s.Save()"
    echo Added VioletClip to Windows Startup (%STARTUP_LNK%).
)
pause
