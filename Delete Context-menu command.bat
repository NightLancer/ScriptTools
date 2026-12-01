@echo off
cd /d "%~dp0"

if exist "Global Persist Swapkey.py" (
    python "Global Persist Swapkey.py" -d
) else (
    "Global Persist Swapkey.exe" -d
)