@echo off
echo.
echo ========================================
echo   ATLES-ECHO Production Start
echo ========================================
echo.

REM Build frontend
echo Building frontend...
cd frontend
call npm run build
if errorlevel 1 (
    echo Frontend build failed!
    pause
    exit /b 1
)
cd ..

echo.
echo Starting ECHO backend with built frontend on port 5001...
cd backend

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)

echo.
echo Starting server on port 5001...
echo Access at: http://localhost:5001
echo.
python -m uvicorn main:app --host 0.0.0.0 --port 5001

pause

