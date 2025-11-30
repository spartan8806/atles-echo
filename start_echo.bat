@echo off
echo.
echo ========================================
echo   ATLES-ECHO Starting...
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "backend\venv" (
    echo Creating virtual environment...
    cd backend
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
    cd ..
) else (
    cd backend
    call venv\Scripts\activate
    cd ..
)

echo.
echo Starting ECHO backend...
cd backend
start cmd /k "venv\Scripts\activate && uvicorn main:app --host 0.0.0.0 --port 5001 --reload"
cd ..

echo.
echo Waiting for backend to start...
timeout /t 5

echo.
echo Starting ECHO frontend...
cd frontend
if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
)
start cmd /k "npm run dev"
cd ..

echo.
echo ========================================
echo   ATLES-ECHO Started!
echo ========================================
echo.
echo Backend: http://localhost:5001
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:5001/docs
echo.
echo Press any key to exit...
pause >nul

