@echo off
python run_project.py
if %errorlevel% neq 0 (
    echo [ERROR] Failed to run run_project.py. Make sure Python is installed and added to PATH.
    pause
)
