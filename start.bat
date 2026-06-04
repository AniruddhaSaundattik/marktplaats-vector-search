@echo off
REM Marktplaats Vector Search - Windows Startup Script
REM This script starts all services: PostgreSQL, Backend API, and Frontend

echo Starting Marktplaats Vector Search Application
echo ==================================================

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed. Please install Python 3.8+
    pause
    exit /b 1
)

REM Check if Node.js is available
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed. Please install Node.js 16+
    pause
    exit /b 1
)

REM Setup Python backend
echo [INFO] Setting up Python backend...
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo [INFO] Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install Python dependencies
if exist "requirements-postgres.txt" (
    echo [INFO] Installing Python dependencies...
    pip install -r requirements-postgres.txt
) else (
    echo [ERROR] requirements-postgres.txt not found
    pause
    exit /b 1
)

REM Set database URL (adjust as needed)
set DATABASE_URL=postgresql://postgres@localhost:5432/marktplaats_vector_db

REM Start backend server
echo [INFO] Starting backend server on port 8000...
start "Backend Server" python postgres_api.py

cd ..

REM Setup Node.js frontend
echo [INFO] Setting up Node.js frontend...
cd frontend

REM Install npm dependencies if node_modules doesn't exist
if not exist "node_modules" (
    echo [INFO] Installing Node.js dependencies...
    npm install
)

REM Start frontend development server
echo [INFO] Starting frontend development server on port 5173...
start "Frontend Server" npm run dev

cd ..

echo.
echo [SUCCESS] Services are starting...
echo ==================================================
echo.
echo Frontend: http://localhost:5173
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo Press any key to exit (this will NOT stop the servers)
pause