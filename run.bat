@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\streamlit.exe" (
    echo [ERROR] .venv not found. Please run setup.bat first.
    pause
    exit /b 1
)

echo Starting CampusAI (local Streamlit app)...
echo Press Ctrl+C in this window to stop.
echo.
".venv\Scripts\streamlit.exe" run app.py
