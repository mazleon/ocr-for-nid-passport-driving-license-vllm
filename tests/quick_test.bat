@echo off
REM Quick load test script for Windows

echo ========================================
echo Starting Quick Load Test
echo ========================================
echo.

REM Check if API is running
echo Checking API health...
curl -s http://localhost:8000/api/v1/health

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo API is not running. Please start it first:
    echo    uvicorn app.main:app --host 0.0.0.0 --port 8000
    exit /b 1
)

echo.
echo API is running
echo.

REM Generate timestamp
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set timestamp=%datetime:~0,8%_%datetime:~8,6%

REM Run quick load test
echo Running load test with 20 users for 3 minutes...
locust -f tests/locustfile.py ^
    --host=http://localhost:8000 ^
    --users 20 ^
    --spawn-rate 5 ^
    --run-time 3m ^
    --headless ^
    --html=reports/quick_test_%timestamp%.html ^
    --csv=reports/quick_test_%timestamp%

echo.
echo Test completed! Check reports/ directory for results.
pause
