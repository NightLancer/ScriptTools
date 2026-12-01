@echo off
cd /d "%~dp0"

if exist "Global Persist Swapkey.py" (
    python "Global Persist Swapkey.py" -a
) else (
    "Global Persist Swapkey.exe" -a
)