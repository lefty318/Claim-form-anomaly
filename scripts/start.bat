@echo off
REM Medical Claims Anomaly Detection System Startup Script for Windows

echo Starting Medical Claims Anomaly Detection System...

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Docker is not running. Please start Docker and try again.
    pause
    exit /b 1
)

REM Check if Docker Compose is available
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Docker Compose is not installed. Please install Docker Compose and try again.
    pause
    exit /b 1
)

REM Create necessary directories
echo Creating necessary directories...
if not exist "data\uploads" mkdir data\uploads
if not exist "models" mkdir models
if not exist "logs" mkdir logs
if not exist "reports" mkdir reports
if not exist "ssl" mkdir ssl

REM Build and start services
echo Building and starting services...
docker-compose up --build -d

REM Wait for services to be ready
echo Waiting for services to be ready...
timeout /t 30 /nobreak >nul

REM Check service health
echo Checking service health...

REM Check Backend
curl -f http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Backend API is ready
) else (
    echo [FAIL] Backend API is not ready
)

REM Check Frontend
curl -f http://localhost:3000 >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Frontend is ready
) else (
    echo [FAIL] Frontend is not ready
)

REM Initialize database
echo Initializing database...
docker-compose exec backend python scripts/init_db.py

echo.
echo [SUCCESS] Medical Claims Anomaly Detection System is now running!
echo.
echo Access the application:
echo   Frontend: http://localhost:3000
echo   Backend API: http://localhost:8000
echo   API Documentation: http://localhost:8000/docs
echo   MLflow UI: http://localhost:5000
echo.
echo Default admin credentials:
echo   Username: admin
echo   Password: admin123
echo.
echo To stop the system, run: docker-compose down
echo To view logs, run: docker-compose logs -f
echo.
pause

