@echo off
REM Cybersecurity RSS Dashboard Launcher
echo.
echo ====================================
echo  Cybersecurity Threat Intelligence
echo  Dashboard Launcher
echo ====================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please run setup first.
    pause
    exit /b 1
)

REM Activate virtual environment and launch Streamlit
echo Starting dashboard...
echo.
echo Dashboard will open in your browser at http://localhost:8501
echo Press Ctrl+C to stop the dashboard
echo.

call venv\Scripts\activate.bat && streamlit run app.py
