@echo off
REM Docker Build Script for ECU Agent (Windows)

echo ==========================================
echo ECU Agent - Docker Build Script
echo ==========================================
echo.

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Error: Docker is not running!
    echo Please start Docker Desktop and try again.
    pause
    exit /b 1
)

echo ✅ Docker is running
echo.

REM Configuration
set IMAGE_NAME=ecu-agent
set IMAGE_TAG=latest
set DEEPSEEK_API_KEY=sk-d78a18225b78463f8868e299a8c0744d

echo Building Docker image...
echo   Image: %IMAGE_NAME%:%IMAGE_TAG%
echo   DeepSeek API Key: %DEEPSEEK_API_KEY:~0,10%...
echo.

REM Build image
docker build ^
  --build-arg DEEPSEEK_API_KEY="%DEEPSEEK_API_KEY%" ^
  -t %IMAGE_NAME%:%IMAGE_TAG% ^
  -f Dockerfile ^
  . || (
    echo ❌ Docker build failed!
    pause
    exit /b 1
)

echo.
echo ✅ Docker image built successfully!
echo.

REM Get image info
echo 📊 Image Information:
docker images %IMAGE_NAME%:%IMAGE_TAG%

echo.
echo ==========================================
echo Build completed successfully!
echo ==========================================
echo.
echo Next steps:
echo 1. Run container:
echo    docker run -d -p 5001:5001 -e DEEPSEEK_API_KEY=your_key %IMAGE_NAME%:%IMAGE_TAG%
echo.
echo 2. Test API:
echo    curl -X POST http://localhost:5001/invocations -H "Content-Type: application/json" -d "{\"question\": \"What is the max temperature?\"}"
echo.
echo 3. View logs:
echo    docker logs -f ^<container_id^>
echo.

pause
